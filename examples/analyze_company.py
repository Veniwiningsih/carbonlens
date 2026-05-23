"""Example: Analyze a company's ESG report."""

import asyncio
from src.engines.carbonlens_engine import CarbonLensEngine
from src.utils.ai_client import AIClient


async def main():
    client = AIClient(api_key="your-api-key")
    engine = CarbonLensEngine(ai_client=client)

    report_text = """
    Apple Inc. Environmental Progress Report 2024.
    Scope 1 emissions: 22,500 tCO2e. Scope 2: 13,400,000 tCO2e.
    Scope 3: 22,100,000 tCO2e. Total: 35,522,500 tCO2e.
    Renewable energy: 100% for corporate operations.
    Net zero target: 2030. Science-based target: Yes (SBTi approved).
    Carbon offsets: 1,500,000 tCO2e. Certifications: ISO 14001, CDP A-.
    """

    result = await engine.analyze(report_text, {"company": "Apple Inc.", "year": 2024})

    print(f"Company: {result['company']}")
    print(f"ESG Score: {result['esg_score']}")
    print(f"Greenwashing Risk: {result['greenwashing_risk']}")
    print(f"Tokens Used: {result['total_tokens_used']:,}")

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
