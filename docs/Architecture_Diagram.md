# docs/Architecture_Diagram.md
"""Architecture Diagram for Zecpath AI Job Portal
================================================

The diagram below uses Mermaid syntax and can be rendered in any markdown viewer that
supports Mermaid (e.g., VS Code, GitHub). It visualises the end‑to‑end hiring pipeline,
including all AI modules and data flow.
"""

```mermaid
flowchart LR
    subgraph Input[Input Layer]
        R[Resume PDF] --> ATS[ATS Engine]
        JD[Job Description TXT] --> ATS
    end
    ATS --> Screening[Voice Screening]
    Screening --> HR[HR Interview AI]
    HR --> Tech[Technical Interview AI]
    Tech --> MT[Machine Test AI]
    MT --> Agg[Cross‑Round Aggregation]
    Agg --> Decision[Final Decision Engine]
    Decision --> Report[Hiring Report Generator]
    Report --> Output[JSON / Human‑readable Report]
    
    subgraph Monitoring[Observability]
        Log[Structured Logs] --> Dashboard[Grafana Dashboard]
        Metrics[Metrics Registry] --> Alert[Alert Rules]
    end
    
    classDef ai fill:#f9f,stroke:#333,stroke-width:1px;
    class ATS,Screening,HR,Tech,MT,Agg,Decision,Report ai;
```

---
*The diagram is intended as a high‑level reference for developers and stakeholders.*
