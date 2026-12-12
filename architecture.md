# LangGraph Architecture

```mermaid
flowchart TD
    A[START] --> B[LLM Node]
    B -->|AIMessage has tool_calls| C[ToolNode]
    C --> D[Tool Results in State]
    D --> B
    B -->|No tool_calls| E[END]

    C --> F[Wikipedia Search]
    C --> G[Calculator]
    C --> H[Citation Generator]
    C --> I[Plot Maker]
    C --> J[Text Summarizer]
    C --> K[CSV Analyzer]
```
