"""Tools for the research assistant agent."""
import ast
import operator as op
import os
import re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")  # no GUI window needed
import matplotlib.pyplot as plt
from langchain_core.tools import tool

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"

# ---------- Tool 1: Wikipedia ----------
@tool
def wikipedia_search(query: str) -> str:
    """Search Wikipedia and return a short summary for a topic."""
    import wikipedia
    try:
        return wikipedia.summary(query, sentences=5, auto_suggest=False)
    except wikipedia.DisambiguationError as e:
        return f"Ambiguous topic. Options: {e.options[:5]}"
    except wikipedia.PageError:
        return "No Wikipedia page found for that topic."
    except Exception as exc:
        return f"Wikipedia request failed: {type(exc).__name__}: {exc}"

# ---------- Tool 2: Calculator (safe, no eval) ----------
_OPS = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul,
        ast.Div: op.truediv, ast.Pow: op.pow, ast.USub: op.neg, ast.Mod: op.mod}

def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("Unsupported expression")

@tool
def calculator(expression: str) -> str:
    """Evaluate a math expression such as '(2500-2000)/2000*100'."""
    try:
        value = _eval(ast.parse(expression, mode="eval").body)
        if isinstance(value, float):
            value = round(value, 12)
            if value.is_integer():
                value = int(value)
        return str(value)
    except Exception as e:
        return f"Calculation error: {e}"

# ---------- Tool 3: Citation generator (APA 7) ----------
@tool
def citation_generator(author: str, year: str, title: str, source: str, url: str = "") -> str:
    """Create an APA-style reference. Use for books, articles or web pages."""
    ref = f"{author} ({year}). {title}. {source}."
    return f"{ref} {url}".strip()

# ---------- Tool 4: Plot maker ----------
@tool
def plot_maker(title: str, labels: list[str], values: list[float], kind: str = "bar") -> str:
    """Make a 'bar' or 'line' chart from labels and numeric values, saved as a PNG."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(6, 4))
    (plt.plot if kind == "line" else plt.bar)(labels, values)
    plt.title(title)
    plt.tight_layout()
    path = OUTPUT_DIR / f"{title.replace(' ', '_').lower()}.png"
    plt.savefig(path)
    plt.close()
    return f"Chart saved to {path}"


# ---------- Tool 5: Text summarizer (extractive, no LLM needed) ----------
@tool
def text_summarizer(text: str, num_sentences: int = 3) -> str:
    """Summarize long text by picking the most important sentences (word-frequency scoring)."""
    from collections import Counter
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    if len(sentences) <= num_sentences:
        return text
    stop = {"the","a","an","is","are","was","were","of","and","to","in","it","that","for","on","with","as","by","at","this","be"}
    words = [w for w in re.findall(r"[a-z']+", text.lower()) if w not in stop]
    freq = Counter(words)
    score = lambda sent: sum(freq.get(w, 0) for w in re.findall(r"[a-z']+", sent.lower())) / (len(sent.split()) + 1)
    top = sorted(sentences, key=score, reverse=True)[:num_sentences]
    return " ".join(s for s in sentences if s in top)   # keep original order

# ---------- Tool 6: CSV loader / analyzer ----------
@tool
def csv_analyzer(file_path: str, column: str = "") -> str:
    """Load a CSV file. Without a column: show shape, column names and a preview.
    With a numeric column: show mean, min, max, sum and count."""
    import csv
    candidate = Path(file_path)
    if not candidate.is_absolute():
        candidate = PROJECT_ROOT / candidate
    try:
        with candidate.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    except FileNotFoundError:
        return f"File not found: {file_path}"
    if not rows:
        return "The CSV file is empty."
    if not column:
        return f"Rows: {len(rows)}, Columns: {list(rows[0].keys())}. First 3 rows: {rows[:3]}"
    try:
        vals = [float(r[column]) for r in rows]
    except (KeyError, ValueError):
        return f"Column '{column}' not found or not numeric. Available: {list(rows[0].keys())}"
    return (f"{column}: count={len(vals)}, sum={sum(vals):.2f}, mean={sum(vals)/len(vals):.2f}, "
            f"min={min(vals)}, max={max(vals)}")

ALL_TOOLS = [wikipedia_search, calculator, citation_generator, plot_maker, text_summarizer, csv_analyzer]
