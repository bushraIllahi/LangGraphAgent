from pathlib import Path

from agent.tools import calculator, citation_generator, csv_analyzer, plot_maker, text_summarizer


def test_calculator_percentage_growth():
    result = calculator.invoke({"expression": "(2500-2000)/2000*100"})
    assert float(result) == 25.0


def test_csv_analysis():
    path = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
    result = csv_analyzer.invoke({"file_path": str(path), "column": "revenue"})
    assert "sum=99000" in result
    assert "mean=16500" in result


def test_plot_maker_creates_png(tmp_path=None):
    result = plot_maker.invoke({
        "title": "test population chart",
        "labels": ["A", "B"],
        "values": [10.0, 20.0],
        "kind": "bar",
    })
    assert "Chart saved to" in result


def test_citation_format():
    result = citation_generator.invoke({
        "author": "LangGraph Authors",
        "year": "2026",
        "title": "LangGraph documentation",
        "source": "LangChain",
        "url": "https://langchain-ai.github.io/langgraph/",
    })
    assert "LangGraph Authors (2026)" in result


def test_summarizer_returns_text():
    text = "LangGraph supports stateful agents. It uses graph nodes and edges. It supports tool calls."
    result = text_summarizer.invoke({"text": text, "num_sentences": 2})
    assert isinstance(result, str)
    assert len(result) > 0
