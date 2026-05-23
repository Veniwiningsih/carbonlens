"""CarbonLens Engine — Main orchestrator for ESG analysis."""

import asyncio
from datetime import datetime

from src.parsers.esg_parser import ESGParser
from src.analyzers.emissions_analyzer import EmissionsAnalyzer


class CarbonLensEngine:
    """Orchestrate ESG analysis pipeline."""

    def __init__(self, ai_client, config=None):
        self.ai = ai_client
        self.config = config or {}
        self.parser = ESGParser()
        self.analyzer = EmissionsAnalyzer(ai_client)
        self.history = []

    async def analyze(self, report_text, metadata=None):
        """Run full ESG analysis on a report."""
        start = datetime.now()
        esg_data = self.parser.parse(report_text, metadata)
        results = await self.analyzer.analyze(esg_data, metadata)

        total_tokens = sum(r.tokens_used for r in results)
        high_risks = len([r for r in results if r.risk_flag == "HIGH"])

        report = {
            "timestamp": start.isoformat(),
            "company": esg_data.company,
            "emissions": {
                "scope1": esg_data.scope1_emissions,
                "scope2": esg_data.scope2_emissions,
                "scope3": esg_data.scope3_emissions,
                "total": esg_data.total_emissions,
            },
            "greenwashing_risk": "HIGH" if high_risks > 2 else "MEDIUM" if high_risks > 0 else "LOW",
            "esg_score": max(100 - high_risks * 15, 20),
            "total_tokens_used": total_tokens,
            "analysis_steps": [
                {"step": r.step, "name": r.name, "risk": r.risk_flag, "tokens": r.tokens_used}
                for r in results
            ],
        }
        self.history.append(report)
        return report

    async def batch_analyze(self, reports):
        """Analyze multiple companies."""
        return [await self.analyze(r["text"], r.get("metadata")) for r in reports]

    def get_summary(self):
        if not self.history:
            return {"status": "no_data"}
        return {
            "total_analyses": len(self.history),
            "total_tokens": sum(r["total_tokens_used"] for r in self.history),
            "avg_esg_score": sum(r["esg_score"] for r in self.history) / len(self.history),
            "high_greenwashing": len([r for r in self.history if r["greenwashing_risk"] == "HIGH"]),
        }
