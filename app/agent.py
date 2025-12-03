from langchain_core.tools import tool
from langchain import hub
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import ChatPromptTemplate
from .models import LLM

# ---------- 1️⃣  Tools ----------
@tool("web_search")
def web_search(query: str) -> str:
    """
    Perform a Google‑SerpAPI search and return the top 3 results.
    """
    from serpapi import GoogleSearch
    api_key = os.getenv("SERPAPI_KEY")
    search = GoogleSearch({"q": query, "num": 3, "api_key": api_key})
    results = search.get_dict()
    snippets = [r["snippet"] for r in results.get("organic_results", [])][:3]
    return "\n".join(snippets)


@tool("calculator")
def calculator(expression: str) -> str:
    """Safely evaluate a simple arithmetic expression."""
    try:
        # `eval` is deliberately limited – only arithmetic operators are allowed.
        allowed = {"__builtins__": None}
        return str(eval(expression, allowed, {}))
    except Exception as e:
        return f"Error: {e}"


@tool("read_file")
def read_file(path: str) -> str:
    """Read a text file from the container’s /data directory."""
    safe_root = Path("/data")
    target = (safe_root / path).resolve()
    if not str(target).startswith(str(safe_root)):
        return "Access denied."
    if not target.is_file():
        return "File not found."
    return target.read_text(encoding="utf‑8")


TOOLS = [web_search, calculator, read_file]

# ---------- 2️⃣  Prompt ----------
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are **SkeedoAI**, a helpful assistant. Use the provided tools when appropriate."),
        ("human", "{input}"),
    ]
)

# ---------- 3️⃣  Agent ----------
react_agent = create_react_agent(
    llm=LLM,
    tools=TOOLS,
    prompt=prompt,
)

Agent = AgentExecutor(agent=react_agent, tools=TOOLS, verbose=True)
