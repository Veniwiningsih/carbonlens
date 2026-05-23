# CarbonLens

**AI-powered carbon & ESG intelligence with deep regulatory reasoning.**

Autonomous ESG analysis that parses corporate disclosures, verifies emissions data, detects greenwashing, and checks compliance against CSRD, EU Taxonomy, TCFD, and Paris Agreement targets.

---

## The Problem

$40 trillion is invested in ESG assets globally, yet 60% of corporate climate claims cannot be independently verified. Greenwashing is rampant — companies make vague net-zero commitments without credible plans or transparent data. With CSRD becoming mandatory in 2024 and EU Taxonomy requirements tightening, companies need automated, rigorous ESG analysis that goes beyond checkbox compliance.

Manual ESG analysis takes weeks per company, costs $50K-200K per engagement, and still misses inconsistencies between reported data and actual commitments.

## The Solution

CarbonLens automates the entire ESG analysis pipeline with deep AI reasoning:

1. **Parse** ESG reports, CDP disclosures, sustainability reports from PDF/HL7/text
2. **Verify** emissions data (Scope 1/2/3) against industry benchmarks
3. **Detect** greenwashing through claim-data inconsistency analysis
4. **Check** compliance against 7 regulatory frameworks simultaneously
5. **Generate** investor-ready reports with actionable recommendations

## Architecture

```
ESG Reports / CDP Disclosures / Sustainability PDFs
                    |
                    v
        +---------------------+
        |    ESG Parser       |
        |  Extract emissions, |
        |  targets, claims    |
        +----------+----------+
                   |
                   v
        +---------------------+
        | Emissions Analyzer  |
        | 10-step reasoning:  |
        | 1. Verify emissions |
        | 2. Target feasibility|
        | 3. Methodology audit|
        | 4. Greenwashing det |
        | 5. CSRD compliance  |
        | 6. EU Taxonomy      |
        | 7. Paris Agreement  |
        | 8. Peer benchmark   |
        | 9. Risk scoring     |
        | 10. Recommendations |
        +----------+----------+
                   |
                   v
        +---------------------+
        |  Report Generator   |
        |  Scorecard, Brief,  |
        |  Compliance Report  |
        +---------------------+
```

## Installation

```bash
git clone https://github.com/Veniwiningsih/carbonlens.git
cd carbonlens
pip install -r requirements.txt
```

## Quick Start

```python
import asyncio
from src.engines.carbonlens_engine import CarbonLensEngine
from src.utils.ai_client import AIClient

async def main():
    client = AIClient(api_key="your-api-key")
    engine = CarbonLensEngine(ai_client=client)

    result = await engine.analyze(
        report_text=open("apple_esg_report.txt").read(),
        metadata={"company": "Apple Inc.", "year": 2024},
    )

    print(f"ESG Score: {result['esg_score']}")
    print(f"Greenwashing Risk: {result['greenwashing_risk']}")
    print(f"Tokens Used: {result['total_tokens_used']:,}")

asyncio.run(main())
```

## Supported Frameworks

| Framework | Scope |
|-----------|-------|
| CSRD | EU Corporate Sustainability Reporting Directive |
| EU Taxonomy | Environmental objectives alignment |
| TCFD | Task Force on Climate-related Financial Disclosures |
| CDP | Carbon Disclosure Project |
| GRI | Global Reporting Initiative |
| SASB | Sustainability Accounting Standards Board |
| Paris Agreement | 1.5°C / 2°C pathway alignment |

## Token Usage

| Operation | Tokens | Frequency |
|-----------|--------|-----------|
| ESG report parsing | 80K/company | 50+ companies/day |
| Deep 10-step analysis | 400K/company | 50 companies/day |
| Peer comparison | 150K/comparison | 200 comparisons/day |
| Report generation | 100K/report | 100 reports/day |
| **Daily total** | **~25M** | |

## Project Structure

```
carbonlens/
├── src/
│   ├── parsers/
│   │   ├── esg_parser.py        # ESG report parsing
│   │   └── carbon_parser.py     # Carbon data extraction
│   ├── analyzers/
│   │   ├── emissions_analyzer.py # 10-step reasoning chain
│   │   └── greenwashing_detector.py
│   ├── engines/
│   │   ├── carbonlens_engine.py  # Main orchestrator
│   │   └── report_generator.py   # Report generation
│   └── utils/
│       ├── ai_client.py          # MiMo API client
│       └── esg_knowledge.py      # Regulatory reference data
├── config/
│   └── default.yaml
├── examples/
│   ├── analyze_company.py
│   └── greenwashing_check.py
├── requirements.txt
├── setup.py
└── LICENSE
```

## License

MIT License

---

**Built with 🌍 AI-Powered Climate Intelligence**
