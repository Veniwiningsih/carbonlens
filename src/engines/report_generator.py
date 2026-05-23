"""
Report Generator — Generate ESG reports in multiple formats.

Generates ESG scorecards, compliance reports, investor briefs,
and plain-language summaries from analysis results.
"""

import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from ..analyzers.emissions_analyzer import ESGScore, RiskLevel
from ..analyzers.greenwashing_detector import GreenwashingReport
from ..parsers.esg_parser import ESGReport
from ..parsers.carbon_parser import CarbonFootprint


class ReportType(Enum):
    SCORECARD = "scorecard"
    COMPLIANCE = "compliance"
    INVESTOR_BRIEF = "investor_brief"
    PLAIN_LANGUAGE = "plain_language"
    COMPARISON = "comparison"
    EXECUTIVE_SUMMARY = "executive_summary"


@dataclass
class GeneratedReport:
    """Generated report output."""
    report_type: ReportType
    title: str = ""
    company_name: str = ""
    generated_at: str = ""
    
    executive_summary: str = ""
    full_content: str = ""
    
    scores: dict[str, float] = field(default_factory=dict)
    findings: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    
    metadata: dict[str, Any] = field(default_factory=dict)


class ReportGenerator:
    """
    Generate ESG reports from analysis results.
    
    Supports multiple report types:
    - ESG Scorecard: Visual summary of all scores
    - Compliance Report: CSRD/EU Taxonomy compliance details
    - Investor Brief: Key metrics for investment decisions
    - Plain Language: Accessible summary for general audiences
    - Comparison: Side-by-side company comparison
    - Executive Summary: High-level overview
    """

    def generate(
        self,
        esg_score: Optional[ESGScore] = None,
        greenwashing_report: Optional[GreenwashingReport] = None,
        esg_report: Optional[ESGReport] = None,
        carbon_footprint: Optional[CarbonFootprint] = None,
        report_type: ReportType = ReportType.SCORECARD,
        company_name: str = "",
    ) -> GeneratedReport:
        """
        Generate a report from analysis results.
        
        Args:
            esg_score: ESG scoring results
            greenwashing_report: Greenwashing detection results
            esg_report: Parsed ESG report data
            carbon_footprint: Parsed carbon footprint data
            report_type: Type of report to generate
            company_name: Company name for the report
            
        Returns:
            GeneratedReport with formatted content
        """
        report = GeneratedReport(
            report_type=report_type,
            company_name=company_name,
            generated_at=datetime.now().isoformat(),
        )
        
        if report_type == ReportType.SCORECARD:
            self._generate_scorecard(report, esg_score, greenwashing_report, esg_report, carbon_footprint)
        elif report_type == ReportType.COMPLIANCE:
            self._generate_compliance(report, esg_score, esg_report, carbon_footprint)
        elif report_type == ReportType.INVESTOR_BRIEF:
            self._generate_investor_brief(report, esg_score, greenwashing_report, carbon_footprint)
        elif report_type == ReportType.PLAIN_LANGUAGE:
            self._generate_plain_language(report, esg_score, greenwashing_report)
        elif report_type == ReportType.EXECUTIVE_SUMMARY:
            self._generate_executive_summary(report, esg_score, greenwashing_report)
        elif report_type == ReportType.COMPARISON:
            self._generate_comparison_placeholder(report)
        
        return report

    def generate_comparison(
        self,
        comparison_data: dict[str, dict[str, Any]],
        results: list[Any],
    ) -> GeneratedReport:
        """Generate a comparison report."""
        report = GeneratedReport(
            report_type=ReportType.COMPARISON,
            title="ESG Comparison Report",
            generated_at=datetime.now().isoformat(),
        )
        
        lines = ["# ESG Comparison Report\n"]
        lines.append(f"Companies compared: {len(comparison_data)}\n")
        
        # Summary table
        lines.append("## Summary\n")
        for company, data in comparison_data.items():
            lines.append(f"### {company}")
            lines.append(f"- Overall ESG Score: {data.get('overall_score', 0):.1f}/100")
            lines.append(f"- Emissions Score: {data.get('emissions_score', 0):.1f}/100")
            lines.append(f"- Greenwashing Risk: {data.get('greenwashing_risk', 0):.1f}/100")
            lines.append(f"- Risk Level: {data.get('risk_level', 'unknown')}")
            lines.append("")
        
        # Rankings
        sorted_companies = sorted(
            comparison_data.items(),
            key=lambda x: x[1].get('overall_score', 0),
            reverse=True,
        )
        
        lines.append("## Rankings\n")
        for i, (company, data) in enumerate(sorted_companies, 1):
            lines.append(f"{i}. {company} — Score: {data.get('overall_score', 0):.1f}/100")
        
        report.full_content = "\n".join(lines)
        report.scores = {
            name: data.get("overall_score", 0)
            for name, data in comparison_data.items()
        }
        
        return report

    def _generate_scorecard(
        self,
        report: GeneratedReport,
        esg_score: Optional[ESGScore],
        gw_report: Optional[GreenwashingReport],
        esg_report: Optional[ESGReport],
        carbon: Optional[CarbonFootprint],
    ):
        """Generate ESG scorecard report."""
        report.title = f"ESG Scorecard: {report.company_name}"
        
        lines = [f"# {report.title}\n"]
        lines.append(f"Generated: {report.generated_at}\n")
        
        if esg_score:
            # Overall score
            lines.append("## Overall ESG Score\n")
            lines.append(f"**{esg_score.overall_score:.1f}/100** ({esg_score.risk_level.value} risk)\n")
            
            # Component scores
            lines.append("## Component Scores\n")
            scores = [
                ("Emissions Verification", esg_score.emissions_score),
                ("Target Feasibility", esg_score.target_score),
                ("Methodology Audit", esg_score.methodology_score),
                ("CSRD Compliance", esg_score.compliance_score),
                ("EU Taxonomy Alignment", esg_score.eu_taxonomy_alignment),
                ("Greenwashing Risk", 100 - esg_score.greenwashing_risk),
            ]
            
            for label, score in scores:
                bar = self._score_bar(score)
                lines.append(f"- {label}: {score:.0f}/100 {bar}")
            
            lines.append("")
            
            # Reasoning chain summary
            lines.append("## 10-Step Reasoning Chain\n")
            for step in esg_score.reasoning_chain:
                lines.append(f"### Step {step.step_number}: {step.name}")
                lines.append(f"Score: {step.score:.0f}/100 | Risk: {step.risk_level.value}")
                for finding in step.findings[:3]:
                    lines.append(f"- {finding}")
                lines.append("")
            
            # Recommendations
            if esg_score.recommendations:
                lines.append("## Recommendations\n")
                for i, rec in enumerate(esg_score.recommendations, 1):
                    lines.append(f"{i}. {rec}")
                lines.append("")
        
        if gw_report:
            lines.append("## Greenwashing Analysis\n")
            lines.append(f"Risk Score: {gw_report.overall_risk_score:.0f}/100")
            lines.append(f"Findings: {gw_report.critical_count} critical, {gw_report.high_count} high, "
                        f"{gw_report.medium_count} medium, {gw_report.low_count} low\n")
            
            if gw_report.findings:
                lines.append("### Key Findings\n")
                for finding in gw_report.findings[:5]:
                    lines.append(f"- [{finding.severity.value.upper()}] {finding.title}")
                    lines.append(f"  {finding.description}")
                lines.append("")
        
        # Carbon footprint data
        if carbon:
            lines.append("## Carbon Footprint\n")
            if carbon.scope_1_tco2e > 0:
                lines.append(f"- Scope 1: {carbon.scope_1_tco2e:,.0f} tCO2e")
            s2 = max(carbon.scope_2_location_tco2e, carbon.scope_2_market_tco2e)
            if s2 > 0:
                lines.append(f"- Scope 2: {s2:,.0f} tCO2e")
            if carbon.scope_3_tco2e > 0:
                lines.append(f"- Scope 3: {carbon.scope_3_tco2e:,.0f} tCO2e")
            if carbon.total_emissions_tco2e > 0:
                lines.append(f"- **Total: {carbon.total_emissions_tco2e:,.0f} tCO2e**")
            if carbon.renewable_energy_pct > 0:
                lines.append(f"- Renewable Energy: {carbon.renewable_energy_pct:.0f}%")
            if carbon.total_offsets_tco2e > 0:
                lines.append(f"- Carbon Offsets: {carbon.total_offsets_tco2e:,.0f} tCO2e")
        
        report.full_content = "\n".join(lines)
        
        if esg_score:
            report.scores = {
                "overall": esg_score.overall_score,
                "emissions": esg_score.emissions_score,
                "targets": esg_score.target_score,
                "methodology": esg_score.methodology_score,
                "compliance": esg_score.compliance_score,
                "greenwashing_risk": esg_score.greenwashing_risk,
                "taxonomy_alignment": esg_score.eu_taxonomy_alignment,
            }
            report.recommendations = esg_score.recommendations

    def _generate_compliance(
        self,
        report: GeneratedReport,
        esg_score: Optional[ESGScore],
        esg_report: Optional[ESGReport],
        carbon: Optional[CarbonFootprint],
    ):
        """Generate regulatory compliance report."""
        report.title = f"CSRD Compliance Report: {report.company_name}"
        
        lines = [f"# {report.title}\n"]
        lines.append(f"Generated: {report.generated_at}\n")
        
        if esg_score:
            lines.append("## CSRD Compliance Status\n")
            lines.append(f"Status: **{esg_score.csrd_compliance.value}**")
            lines.append(f"Compliance Score: {esg_score.compliance_score:.0f}/100\n")
            
            lines.append("## EU Taxonomy Alignment\n")
            lines.append(f"Alignment Score: {esg_score.eu_taxonomy_alignment:.0f}/100\n")
            
            # CSRD requirements
            lines.append("## ESRS Requirements Checklist\n")
            csrd_steps = [s for s in esg_score.reasoning_chain if s.name == "CSRD Compliance"]
            if csrd_steps:
                for finding in csrd_steps[0].findings:
                    lines.append(f"- {finding}")
            
            lines.append("\n## Paris Agreement Alignment\n")
            lines.append(f"Gap to 1.5°C pathway: {esg_score.paris_agreement_gap:.0f}%")
            
            # Detailed requirements
            lines.append("\n## Detailed Requirements\n")
            requirements = [
                ("E1: Climate Change", "Scope 1, 2, 3 emissions, reduction targets, transition plan"),
                ("E2: Pollution", "Emissions to air, water, soil, microplastics"),
                ("E3: Water & Marine", "Water consumption, water stress, marine resources"),
                ("E4: Biodiversity", "Impact on biodiversity,生态系统 services"),
                ("E5: Circular Economy", "Resource inflows/outflows, waste management"),
                ("S1: Own Workforce", "Working conditions, health & safety, diversity"),
                ("S2: Value Chain Workers", "Supply chain labor standards"),
                ("S3: Affected Communities", "Community impact, indigenous rights"),
                ("S4: Consumers & End Users", "Product safety, information privacy"),
                ("G1: Business Conduct", "Corporate culture, management, lobbying"),
            ]
            
            for code, description in requirements:
                lines.append(f"### {code}")
                lines.append(f"- {description}")
                lines.append("")
        
        report.full_content = "\n".join(lines)

    def _generate_investor_brief(
        self,
        report: GeneratedReport,
        esg_score: Optional[ESGScore],
        gw_report: Optional[GreenwashingReport],
        carbon: Optional[CarbonFootprint],
    ):
        """Generate investor-focused brief."""
        report.title = f"ESG Investor Brief: {report.company_name}"
        
        lines = [f"# {report.title}\n"]
        lines.append(f"Generated: {report.generated_at}\n")
        
        lines.append("## Key Metrics\n")
        
        if esg_score:
            lines.append(f"- **ESG Score**: {esg_score.overall_score:.1f}/100")
            lines.append(f"- **Risk Level**: {esg_score.risk_level.value}")
            lines.append(f"- **CSRD Compliance**: {esg_score.csrd_compliance.value}")
            lines.append(f"- **EU Taxonomy Alignment**: {esg_score.eu_taxonomy_alignment:.0f}/100")
        
        if gw_report:
            lines.append(f"- **Greenwashing Risk**: {gw_report.overall_risk_score:.0f}/100")
        
        if carbon:
            lines.append(f"- **Total Emissions**: {carbon.total_emissions_tco2e:,.0f} tCO2e")
            if carbon.carbon_intensity_per_revenue > 0:
                lines.append(f"- **Carbon Intensity**: {carbon.carbon_intensity_per_revenue:,.0f} tCO2e/$M")
            lines.append(f"- **Renewable Energy**: {carbon.renewable_energy_pct:.0f}%")
        
        lines.append("\n## Investment Risk Assessment\n")
        
        if esg_score:
            # Risk factors
            if esg_score.greenwashing_risk > 50:
                lines.append("⚠️ **HIGH GREENWASHING RISK**: Claims not fully supported by data")
            if esg_score.csrd_compliance.value == "non_compliant":
                lines.append("⚠️ **CSRD NON-COMPLIANT**: May face regulatory penalties")
            if esg_score.paris_agreement_gap > 20:
                lines.append("⚠️ **PARIS MISALIGNMENT**: Targets below 1.5°C pathway")
            
            if esg_score.overall_score >= 70:
                lines.append("✓ **STRONG ESG PROFILE**: Low ESG investment risk")
            elif esg_score.overall_score >= 50:
                lines.append("— **MODERATE ESG PROFILE**: Some areas need improvement")
            else:
                lines.append("⚠️ **WEAK ESG PROFILE**: Significant ESG risks identified")
        
        lines.append("\n## Key Recommendations for Engagement\n")
        if esg_score and esg_score.recommendations:
            for i, rec in enumerate(esg_score.recommendations[:5], 1):
                lines.append(f"{i}. {rec}")
        
        report.full_content = "\n".join(lines)

    def _generate_plain_language(
        self,
        report: GeneratedReport,
        esg_score: Optional[ESGScore],
        gw_report: Optional[GreenwashingReport],
    ):
        """Generate plain-language summary."""
        report.title = f"ESG Summary: {report.company_name}"
        
        lines = [f"# {report.title}\n"]
        lines.append("A plain-language summary of environmental and climate performance.\n")
        
        if esg_score:
            score = esg_score.overall_score
            
            # Translate score to plain language
            if score >= 80:
                grade = "Excellent"
                summary = "This company has strong environmental practices and transparent reporting."
            elif score >= 60:
                grade = "Good"
                summary = "This company shows solid environmental commitment with some areas for improvement."
            elif score >= 40:
                grade = "Fair"
                summary = "This company has basic environmental practices but needs significant improvement."
            elif score >= 20:
                grade = "Poor"
                summary = "This company has weak environmental practices and high climate risk."
            else:
                grade = "Very Poor"
                summary = "This company has minimal environmental action and high greenwashing risk."
            
            lines.append(f"**Overall Grade: {grade}** ({score:.0f}/100)\n")
            lines.append(f"{summary}\n")
            
            # Key points in simple language
            lines.append("## What This Means\n")
            
            if esg_score.emissions_score >= 70:
                lines.append("✓ The company provides reliable emissions data")
            elif esg_score.emissions_score >= 40:
                lines.append("— The company shares some emissions data, but gaps exist")
            else:
                lines.append("✗ The company's emissions data is incomplete or unreliable")
            
            if esg_score.target_score >= 70:
                lines.append("✓ The company has clear, achievable climate targets")
            elif esg_score.target_score >= 40:
                lines.append("— The company has climate targets, but they may not be ambitious enough")
            else:
                lines.append("✗ The company lacks meaningful climate targets")
            
            if esg_score.greenwashing_risk < 30:
                lines.append("✓ The company's claims match its actual data")
            elif esg_score.greenwashing_risk < 60:
                lines.append("— Some of the company's claims may not be fully supported")
            else:
                lines.append("✗ There are significant gaps between claims and actual performance")
        
        if gw_report and gw_report.findings:
            lines.append("\n## Issues Found\n")
            for finding in gw_report.findings[:3]:
                lines.append(f"- {finding.title}: {finding.description[:100]}")
        
        report.full_content = "\n".join(lines)

    def _generate_executive_summary(
        self,
        report: GeneratedReport,
        esg_score: Optional[ESGScore],
        gw_report: Optional[GreenwashingReport],
    ):
        """Generate executive summary."""
        report.title = f"ESG Executive Summary: {report.company_name}"
        
        lines = [f"# {report.title}\n"]
        lines.append(f"Generated: {report.generated_at}\n")
        
        if esg_score:
            lines.append(f"**ESG Score: {esg_score.overall_score:.1f}/100** | "
                        f"Risk: {esg_score.risk_level.value}\n")
            
            # Top findings
            lines.append("## Key Findings\n")
            for step in esg_score.reasoning_chain[:5]:
                if step.findings:
                    lines.append(f"- **{step.name}**: {step.findings[0]}")
            lines.append("")
            
            # Priority actions
            lines.append("## Priority Actions\n")
            for i, rec in enumerate(esg_score.recommendations[:3], 1):
                lines.append(f"{i}. {rec}")
        
        if gw_report and gw_report.overall_risk_score > 30:
            lines.append(f"\n## Greenwashing Alert\n")
            lines.append(f"Risk Score: {gw_report.overall_risk_score:.0f}/100")
            lines.append(f"{gw_report.summary}")
        
        report.full_content = "\n".join(lines)

    def _generate_comparison_placeholder(self, report: GeneratedReport):
        """Placeholder for comparison report generation."""
        report.title = "ESG Comparison Report"
        report.full_content = "Use generate_comparison() method for multi-company comparison."

    def _score_bar(self, score: float) -> str:
        """Generate a text-based score bar."""
        filled = int(score / 10)
        empty = 10 - filled
        return f"[{'█' * filled}{'░' * empty}]"
