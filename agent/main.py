"""Command-line runner and reproducible evaluation script for the LangGraph agent."""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from agent.graph import build_graph

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"
RESULTS_PATH = OUTPUT_DIR / "sample_outputs.json"
MAX_RATE_LIMIT_RETRIES = 5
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
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        temperature=0,
        max_tokens=512,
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


def is_rate_limit_error(exc: Exception) -> bool:
    return getattr(exc, "status_code", None) == 429 or "ratelimit" in type(exc).__name__.lower()


def rate_limit_delay(exc: Exception, attempt: int) -> float:
    match = re.search(
        r"try again in\s+([\d.]+)\s*(milliseconds|millisecond|ms|seconds|second|secs|sec|s|minutes|minute|min|m)\b",
        str(exc),
        re.IGNORECASE,
    )
    if match:
        delay = float(match.group(1))
        unit = match.group(2).lower()
        if unit in {"milliseconds", "millisecond", "ms"}:
            delay /= 1000
        elif unit in {"minutes", "minute", "min", "m"}:
            delay *= 60
        return min(delay + 0.5, 180)
    return min(2 ** attempt, 60)


def invoke_with_rate_limit_retry(app, payload, sleep=time.sleep):
    for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):
        try:
            return app.invoke(payload)
        except Exception as exc:
            if not is_rate_limit_error(exc) or attempt >= MAX_RATE_LIMIT_RETRIES:
                raise
            delay = rate_limit_delay(exc, attempt)
            print(
                f"Groq rate limit reached. Retrying in {delay:.1f} seconds "
                f"({attempt + 1}/{MAX_RATE_LIMIT_RETRIES})...",
                file=sys.stderr,
                flush=True,
            )
            sleep(delay)


def save_records(records: list[dict]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(
        json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def run_one(app, query: str) -> dict:
    started = time.perf_counter()
    result = invoke_with_rate_limit_retry(app, {"messages": [("user", query)]})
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
    queries_to_run = [" ".join(queries)] if len(queries) == 1 and not args.demo else queries
    records = []
    for index, query in enumerate(queries_to_run, start=1):
        print(f"\n[{index}/{len(queries_to_run)}] USER: {query}", flush=True)
        try:
            record = run_one(app, query)
        except Exception as exc:
            record = {"query": query, "error": f"{type(exc).__name__}: {exc}"}
            records.append(record)
            save_records(records)
            print(f"Query failed: {record['error']}", file=sys.stderr)
            print(f"Saved completed results to {RESULTS_PATH}", file=sys.stderr)
            return 1
        records.append(record)
        save_records(records)
        print(f"TOOL CALLS: {json.dumps(record['tool_calls'], ensure_ascii=False)}")
        print(f"ANSWER: {record['answer']}", flush=True)

    print(f"\nSaved evaluation output to {RESULTS_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
