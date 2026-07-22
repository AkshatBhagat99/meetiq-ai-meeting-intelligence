# Architecture

```text
Synthetic transcript generator / TXT upload
                    |
                    v
        Preprocessing and parsing
        - speaker normalization
        - sentence cleanup
        - deadline normalization
                    |
                    v
      Intelligence extraction layer
      - action item rules
      - sentence classifier
      - decisions / risks / questions
                    |
                    v
       Analytical storage layer
       - CSV exports
       - SQLite star-like model
       - SQL controls and views
                    |
                    v
         Analytics and modeling
         - KPI calculation
         - recurring-topic analysis
         - overdue-risk classifier
                    |
                    v
         Consumption experience
         - Streamlit dashboard
         - Power BI build guide
         - notebooks and SQL library
```

## Design choices

- **Local-first:** the MVP does not require a paid API and does not transmit uploaded transcripts.
- **Structured outputs:** AI/NLP output is stored in normalized fact tables rather than only displayed as a narrative summary.
- **Explainable baseline:** the rules engine is readable and testable; the ML models provide a second analytical layer.
- **Reproducible:** a fixed random seed rebuilds the same portfolio dataset and model artifacts.
- **Extensible:** the extraction layer can later be replaced or supplemented with an LLM returning validated JSON.
