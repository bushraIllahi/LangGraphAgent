"""Generate the technical report as a Word document."""
from pathlib import Path
import json

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def add_heading(document, text, level=1):
    document.add_heading(text, level=level)


def add_bullets(document, items):
    for item in items:
        document.add_paragraph(item, style="List Bullet")


def main():
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Technical Report")
    run.bold = True
    run.font.size = Pt(20)

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run("Design and Implementation of a Multi-Tool AI Agent Using LangGraph")

    meta = document.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run(
        "Military College of Signals, NUST\n"
        "Advanced Software Engineering (SE-860), Fall-2026\n"
        "Assignment No. 3 | MSSE33"
    )

    document.add_page_break()

    add_heading(document, "1. Introduction and Goal", 1)
    document.add_paragraph(
        "The project implements a stateful research and data-analysis agent using LangGraph. "
        "Its goal is to accept natural-language queries, invoke appropriate external or local tools, "
        "maintain message state across tool exchanges, and produce a transparent final answer."
    )

    add_heading(document, "2. Methodology", 1)
    document.add_paragraph(
        "The implementation follows a graph-based agent pattern: an LLM node receives system and user "
        "messages, decides whether to call tools, and returns a final response when no tool call is required. "
        "Requested tools execute in a ToolNode, return tool messages to state, and route back to the LLM."
    )

    add_heading(document, "3. LangGraph Structure", 1)
    add_bullets(document, [
        "START -> llm: begins each conversation.",
        "llm -> tools: enabled by tool calls detected by tools_condition.",
        "llm -> END: enabled when the LLM produces a normal response.",
        "tools -> llm: sends tool results back for another reasoning step.",
    ])
    document.add_paragraph(
        "State is represented by a TypedDict containing an annotated messages list. "
        "The add_messages reducer appends or replaces messages without requiring custom merge logic."
    )

    add_heading(document, "4. Nodes and Edges", 1)
    table = document.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = table.rows[0].cells
    headers[0].text = "Component"
    headers[1].text = "Type"
    headers[2].text = "Purpose"
    rows = [
        ("llm", "Node", "Interpret input and decide whether tools are needed"),
        ("tools", "ToolNode", "Execute tool calls and produce ToolMessages"),
        ("START -> llm", "Edge", "Initialize the graph"),
        ("llm -> tools / END", "Conditional edge", "Route based on tool calls"),
        ("tools -> llm", "Edge", "Resume reasoning after tool execution"),
    ]
    for component, kind, purpose in rows:
        cells = table.add_row().cells
        cells[0].text = component
        cells[1].text = kind
        cells[2].text = purpose

    add_heading(document, "5. Tools Used", 1)
    tool_rows = [
        ("Wikipedia Search", "Fact retrieval", "Wikipedia Python package"),
        ("Calculator", "Safe arithmetic", "AST-based expression parser"),
        ("Citation Generator", "Reference formatting", "APA 7-style text"),
        ("Plot Maker", "Visualization", "Matplotlib"),
        ("Text Summarizer", "Summarization", "Extractive word-frequency scoring"),
        ("CSV Analyzer", "Data analysis", "Python CSV and statistics"),
    ]
    table = document.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Tool"
    table.rows[0].cells[1].text = "Function"
    table.rows[0].cells[2].text = "Implementation"
    for tool, function, implementation in tool_rows:
        cells = table.add_row().cells
        cells[0].text = tool
        cells[1].text = function
        cells[2].text = implementation

    add_heading(document, "6. System Architecture", 1)
    document.add_paragraph(
        "The architecture is documented in architecture.md and exported as a graph image when "
        "langgraph_agent/main.py is run with a valid API key."
    )

    add_heading(document, "7. Setup and API Key Requirement", 1)
    document.add_paragraph(
        "A Groq API key is required for live LLM reasoning. Create it at console.groq.com, copy "
        ".env.example to .env, and set GROQ_API_KEY=gsk_... locally. The key must not be committed."
    )
    document.add_paragraph(
        "No OpenAI API key or database credential is required for this implementation."
    )

    add_heading(document, "8. Experiment Design", 1)
    document.add_paragraph(
        "Five assignment queries cover factual lookup, arithmetic, visualization, citation, "
        "and multi-step lookup/calculation. Direct tool validation is also provided in tests/test_tools.py."
    )

    queries = [
        ("Q1", "Who was Alan Turing? Give a short summary.", "wikipedia_search", "Factual summary"),
        ("Q2", "Revenue increased from 2000 to 2500; calculate growth.", "calculator", "25 percent"),
        ("Q3", "Plot Pakistan 240, India 1430, Bangladesh 173 million.", "plot_maker", "Bar chart PNG"),
        ("Q4", "Summarize LangGraph and provide an APA 7 reference.", "text/citation tools", "Summary and reference"),
        ("Q5", "Find Pakistan GDP on Wikipedia and calculate 5 percent.", "Wikipedia -> calculator", "Multi-step chain"),
    ]
    table = document.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    for i, text in enumerate(["ID", "Query", "Expected Tool", "Expected Outcome"]):
        table.rows[0].cells[i].text = text
    for row in queries:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = text

    add_heading(document, "9. Results", 1)
    document.add_paragraph(
        "The test suite verifies safe arithmetic, CSV totals and averages, APA reference formatting, "
        "text summarization, and PNG chart creation. The live five-query trace depends on a locally "
        "configured GROQ_API_KEY and can be generated with: python -m agent.main --demo"
    )
    document.add_paragraph(
        "Direct offline verification produced: percentage growth = 25.0, population chart = "
        "population_of_south_asian_countries.png, APA citation = successfully formatted, and "
        "5 percent of 393 = 19.65."
    )
    document.add_paragraph(
        "A live Groq run was subsequently completed using openai/gpt-oss-20b. "
        "The five assignment queries invoked the Wikipedia, calculator, plot, and citation tools "
        "and produced a 25 percent revenue growth result, a population chart, an APA 7 citation, "
        "and a GDP percentage calculation."
    )

    add_heading(document, "10. Strengths", 1)
    add_bullets(document, [
        "Stateful graph with an explicit tool loop",
        "Six integrated tools and safe calculator parsing",
        "Reusable ToolNode and typed message state",
        "Headless chart generation and reproducible CSV analysis",
        "Environment-based secret handling",
        "README, notebook, tests, architecture, and generated outputs",
    ])

    add_heading(document, "11. Limitations", 1)
    add_bullets(document, [
        "Requires network access and a valid Groq API key",
        "Wikipedia summaries may vary or be unavailable for ambiguous topics",
        "The summarizer is extractive rather than semantic",
        "Tool and LLM outputs are not yet persisted in a database",
        "No authentication or production-scale guardrails are implemented",
    ])

    add_heading(document, "12. Potential Improvements", 1)
    add_bullets(document, [
        "Use a persistent checkpointer for resumable conversations",
        "Add retries, tracing, and structured cost/latency metrics",
        "Integrate a vector database or document retrieval",
        "Add human approval for external or destructive actions",
        "Expand tests with mock LLM calls and end-to-end graph traces",
    ])

    add_heading(document, "13. References", 1)
    references = [
        "LangGraph. (2026). LangGraph documentation. LangChain. https://langchain-ai.github.io/langgraph/",
        "LangChain. (2026). LangChain Python documentation. https://python.langchain.com/",
        "Groq. (2026). Groq API documentation. https://console.groq.com/docs/",
        "Wikipedia. (2026). Alan Turing. https://en.wikipedia.org/wiki/Alan_Turing",
        "Waskom, M., & Matplotlib developers. (2026). Matplotlib documentation.",
    ]
    for ref in references:
        p = document.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.25)

    document.save(PROJECT_ROOT / "technical_report.docx")
    print(PROJECT_ROOT / "technical_report.docx")


if __name__ == "__main__":
    main()
