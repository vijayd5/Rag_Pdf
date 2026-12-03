"""Product catalog assistant — migrated from the notebook's ToolCallingAgent.

Chat UI + tool-calling loop against system.ai.gpt-oss-120b via the Unity Gateway,
with UC function tools and an AI Search (vector search) retriever tool.
"""
import json
import logging
import uuid

from flask import Flask, Response, request

from databricks_openai import DatabricksOpenAI, UCFunctionToolkit, VectorSearchRetrieverTool
from databricks.sdk import WorkspaceClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("products-info-agent")

app = Flask(__name__)

LLM_ENDPOINT = "system.ai.gpt-oss-120b"

SYSTEM_PROMPT = (
    "You are a helpful product catalog assistant. Use the available tools to answer "
    "questions about products, their documentation, warranty and return policies, and "
    "customer service history. Base product answers on retrieved documentation and "
    "tool output; say so when information is not available."
)

UC_TOOL_NAMES = [
    "pdf_product_catalog.products_info.get_service_history",
    "pdf_product_catalog.products_info.get_return_policy",
]

# ---------------------------------------------------------------- tools
tools = []  # each entry: {"name": str, "spec": dict, "exec": callable}


def _make_uc_exec(udf_name):
    """Build an executor for a UC function tool (binds udf_name via closure)."""
    def exec_fn(**kwargs):
        from unitycatalog.ai.core.base import get_uc_function_client
        result = get_uc_function_client().execute_function(udf_name, kwargs)
        return result.error if result.error is not None else result.value
    return exec_fn


def _register_uc_tools():
    toolkit = UCFunctionToolkit(function_names=UC_TOOL_NAMES)
    for spec in toolkit.tools:
        spec["function"].pop("strict", None)
        name = spec["function"]["name"]
        udf_name = name.replace("__", ".")
        tools.append({"name": name, "spec": spec, "exec": _make_uc_exec(udf_name)})


def _register_vs_tool():
    vs_tool = VectorSearchRetrieverTool(
        index_name="pdf_product_catalog.products_info.product_docs_index",
        num_results=5,
        # The Apps runtime sets DATABRICKS_HOST/CLIENT_ID/CLIENT_SECRET; an explicit
        # oauth-m2m WorkspaceClient makes the underlying VectorSearchClient use them.
        workspace_client=WorkspaceClient(),
    )
    spec = vs_tool.tool
    spec["function"].pop("strict", None)
    tools.append({
        "name": spec["function"]["name"],
        "spec": spec,
        "exec": vs_tool.execute,
    })


_register_uc_tools()
_register_vs_tool()
TOOLS_BY_NAME = {t["name"]: t for t in tools}
TOOL_SPECS = [t["spec"] for t in tools]
logger.info("registered tools: %s", list(TOOLS_BY_NAME))

llm = DatabricksOpenAI(use_ai_gateway=True)

MAX_ITER = 8
sessions = {}  # session_id -> list[dict] conversation history


def run_agent(session_id: str, user_text: str):
    """Tool-calling loop; yields SSE events (tool use, final answer, done)."""
    hist = sessions.setdefault(session_id, [])
    hist.append({"role": "user", "content": user_text})
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + hist[-24:]

    def sse(event, payload):
        return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"

    try:
        for _ in range(MAX_ITER):
            resp = llm.chat.completions.create(
                model=LLM_ENDPOINT,
                messages=messages,
                tools=TOOL_SPECS,
            )
            msg = resp.choices[0].message

            if not msg.tool_calls:
                answer = msg.content or ""
                hist.append({"role": "assistant", "content": answer})
                yield sse("answer", {"text": answer})
                yield sse("done", {})
                return

            messages.append({
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in msg.tool_calls
                ],
            })

            for tc in msg.tool_calls:
                try:
                    args = json.loads(tc.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                yield sse("tool", {"name": tc.function.name, "args": args})
                try:
                    tool = TOOLS_BY_NAME[tc.function.name]
                    result = tool["exec"](**args)
                except Exception as e:  # keep the loop alive on a single tool failure
                    logger.exception("tool %s failed", tc.function.name)
                    result = f"Tool error: {e}"
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": str(result)[:8000],
                })

        yield sse("answer", {"text": "Reached the maximum number of tool iterations."})
        yield sse("done", {})
    except Exception as e:
        logger.exception("agent run failed")
        yield sse("error", {"message": str(e)})
        yield sse("done", {})


PAGE = r"""<!doctype html>
<html><head><meta charset="utf-8"><title>Products Info Agent</title>
<style>
  body{font-family:sans-serif;max-width:760px;margin:24px auto;padding:0 12px;background:#f7f7f8}
  h1{font-size:1.2rem}
  #chat{height:55vh;overflow-y:auto;border:1px solid #ddd;border-radius:8px;background:#fff;padding:12px}
  .msg{margin:6px 0;white-space:pre-wrap}
  .user{color:#06c}.tool{color:#888;font-size:.85rem;font-style:italic}
  .err{color:#c00}
  form{display:flex;gap:8px;margin-top:8px}
  input{flex:1;padding:8px;border:1px solid #ccc;border-radius:6px}
  button{padding:8px 16px}
</style></head><body>
<h1>Products Info Agent (gpt-oss-120b)</h1>
<div id="chat"></div>
<form id="f"><input id="q" placeholder="Ask about products, warranty, return policy, service history..." autocomplete="off"><button>Send</button></form>
<script>
const chat=document.getElementById('chat');const SID=crypto.randomUUID();
function add(cls,text){const d=document.createElement('div');d.className='msg '+cls;d.textContent=text;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;return d}
document.getElementById('f').onsubmit=async e=>{
  e.preventDefault();const q=document.getElementById('q').value.trim();if(!q)return;
  document.getElementById('q').value='';add('user',q);const out=add('','');
  const resp=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({text:q,session:SID})});
  const reader=resp.body.getReader();const dec=new TextDecoder();let buf='';
  while(true){const{done,value}=await reader.read();if(done)break;buf+=dec.decode(value,{stream:true});
    let i;while((i=buf.indexOf('\n\n'))>=0){const ev=buf.slice(0,i);buf=buf.slice(i+2);
      const el=ev.match(/^event: (.*)$/m);const dl=ev.match(/^data: (.*)$/m);
      if(!el||!dl)continue;const t=el[1],data=JSON.parse(dl[1]);
      if(t==='tool')add('tool','→ calling tool: '+data.name);
      if(t==='answer')out.textContent+=data.text;
      if(t==='error')out.className='msg err',out.textContent=data.message;}}};
</script></body></html>"""


@app.get("/")
def index():
    return PAGE


@app.get("/health")
def health():
    return {"status": "ok", "tools": list(TOOLS_BY_NAME)}


@app.post("/chat")
def chat():
    body = request.get_json(force=True, silent=True) or {}
    text = (body.get("text") or "").strip()
    if not text:
        return {"error": "empty text"}, 400
    sid = body.get("session") or uuid.uuid4().hex
    if len(sessions) > 50:  # drop oldest sessions to bound memory
        sessions.pop(next(iter(sessions)))
    return Response(
        run_agent(sid, text),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
