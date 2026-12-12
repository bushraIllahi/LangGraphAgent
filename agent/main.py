"""Command-line runner and reproducible evaluation script for the LangGraph agent."""
import argparse
import json
import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from agent.graph import build_graph

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"
load_dotenv(PROJECT_ROOT / ".env")

QUERIES = [
    "Who was Alan Turing? Give a short summary.",
    "If a company's revenue increased from 2000 to 2500, calculate the percentage growth.",
    "Create a bar chart of the population of Pakistan, India, and Bangladesh in millions: 240, 1430, and 173.",
    "Summarize the LangGraph documentation topic and provide an APA 7 reference.",
    "Find the GDP of Pakistan from Wikipedia, then calculate 5% of it.",
]


def create_app():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not set. Create a free Groq API key at "
            "https://console.groq.com and store it in a local .env file."
        )
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=0,
        api_key=api_key,
    )
    app = build_graph(llm)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        mermaid = app.get_graph().draw_mermaid_png()
        (OUTPUT_DIR / "langgraph_architecture.png").write_bytes(mermaid)
    except Exception as exc:
        print(f"Warning: architecture PNG export failed: {exc}", file=sys.stderr)
    return app


def run_one(app, query: str) -> dict:
    started = time.perf_counter()
    result = app.invoke({"messages": [("user", query)]})
    elapsed = time.perf_counter() - started
    tool_calls = []
    for message in result["messages"]:
        for call in getattr(message, "tool_calls", None) or []:
            tool_calls.append({"name": call["name"], "args": call["args"]})
    answer = result["messages"][-1].content
    return {
        "query": query,
        "answer": answer,
        "tool_calls": tool_calls,
        "tool_count": len(tool_calls),
        "latency_seconds": round(elapsed, 3),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the LangGraph multi-tool agent")
    parser.add_argument("query", nargs="*", help="One custom query; omit to run the demo")
    parser.add_argument("--demo", action="store_true", help="Run the five assignment queries")
    args = parser.parse_args()

    try:
        app = create_app()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    queries = args.query if args.query else (QUERIES if args.demo else QUERIES)
    records = [run_one(app, " ".join(queries) if len(queries) == 1 and not args.demo else query)
               for query in ([" ".join(queries)] if len(queries) == 1 and not args.demo else queries)]

    print(json.dumps(records, indent=2, ensure_ascii=False))
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "sample_outputs.json").write_text(
        json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"\nSaved evaluation output to {OUTPUT_DIR / 'sample_outputs.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
