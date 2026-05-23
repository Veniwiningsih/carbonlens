"""
Greenwashing Detector — Detect inconsistencies between ESG claims and data.

Identifies vague commitments, missing baselines, unverifiable offsets,
cherry-picked metrics, and other greenwashing indicators.
"""

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional

from ..parsers.esg_parser import ESGReport, Commitment, ClimateTarget
from ..parsers.carbon_parser import CarbonFootprint


class GreenwashingFlag(Enum):
    VAGUE_COMMITMENT = "vague_commitment"
    MISSING_BASELINE = "missing_baseline"
    UNVERIFIABLE_OFFSET = "unverifiable_offset"
    CHERRY_PICKED_SCOPE = "cherry_picked_scope"
    NO_THIRD_PARTY = "no_third_party_verification"
    INCONSISTENT_DATA = "inconsistent_data"
    MISLEADING_METRIC = "misleading_metric"
    SELECTIVE_DISCLOSURE = "selective_disclosure"
    ASPIRATIONAL_ONLY = "aspirational_only"
    GREENWASHING_LANGUAGE = "greenwashing_language"
    OFFSET_OVERRELIANCE = "offset_overreliance"
    MISSING_SCOPE_3 = "missing_scope_3"


class Severity(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class GreenwashingFinding:
    """Single greenwashing finding."""
    flag: GreenwashingFlag
    severity: Severity
    title: str
    description: str
    evidence: str = ""
    recommendation: str = ""
    source_text: str = ""
    confidence: float = 0.0


@dataclass
class GreenwashingReport:
    """Complete greenwashing analysis report."""
    company_name: str = ""
    overall_risk_score: float = 0.0  # 0-100, higher = more greenwashing risk
    findings: list[GreenwashingFinding] = field(default_factory=list)
    
    critical_count: int = 0
    high_count: int = 0
    medium_count: int = 0
    low_count: int = 0
    
    claims_vs_data_score: float = 0.0
    transparency_score: float = 0.0
    accountability_score: float = 0.0
    
    summary: str = ""
    detailed_analysis: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


class GreenwashingDetector:
    """
    Detect greenwashing in corporate ESG disclosures.
    
    Analyzes claims, commitments, targets, and reported data for
    inconsistencies, vague language, missing evidence, and other
    indicators of greenwashing.
    """

    # Vague/aspirational language patterns
    VAGUE_PATTERNS = [
        (r"\baim(?:ing)?\s+to\b", "Aspiration without commitment"),
        (r"\bstriv(?:e|ing)\s+(?:to|for)\b", "Vague aspiration"),
        (r"\bworking\s+towards\b", "No concrete commitment"),
        (r"\bexploring\s+(?:ways|options|opportunities)\b", "Exploratory only"),
        (r"\bconsidering\s+(?:how|ways|whether)\b", "No action commitment"),
        (r"\baspiring\s+to\b", "Aspiration without plan"),
        (r"\bplans?\s+to\b", "Future intent, no current action"),
        (r"\bintends?\s+to\b", "Intent without commitment"),
        (r"\bseeks?\s+to\b", "Seeking, not achieving"),
        (r"\bcommitted\s+to\s+achieving\b", "Commitment to achieve, not action"),
        (r"\bvision\s+(?:of|for)\b", "Vision statement, not plan"),
        (r"\bgoal\s+(?:of|is)\s+to\b", "Goal without action plan"),
        (r"\bpledge\s+to\b", "Pledge without accountability"),
        (r"\bambition\s+(?:of|is)\s+to\b", "Ambition without commitment"),
    ]

    # Greenwashing language patterns
    GREENWASHING_LANGUAGE = [
        (r"\b(?:eco|green|sustainable|clean|natural|earth)[\s-]*(?:friendly|conscious|aware)\b", 
         "Marketing buzzword without substance"),
        (r"\bcarbon[\s-]*neutral\b(?!.*(?:verified|assured|certified))", 
         "Carbon neutral claim without verification"),
        (r"\bnet[\s-]*zero\b(?!.*(?:pathway|plan|target|roadmap))", 
         "Net-zero claim without pathway"),
        (r"\b100\s*%\s*(?:renewable|green|clean)\b(?!.*(?:verified|certified|evidence))", 
         "100% claim without verification"),
        (r"\bzero[\s-]*emission\b(?!.*(?:scope|verified))", 
         "Zero emission claim without scope clarification"),
        (r"\bcarbon[\s-]*free\b", "Misleading term — no product is truly carbon free"),
        (r"\bclimate[\s-]*positive\b", "Potentially misleading — needs rigorous definition"),
        (r"\bclimate[\s-]*negative\b", "Potentially misleading — needs rigorous definition"),
    ]

    def analyze(
        self,
        report: Optional[ESGReport] = None,
        footprint: Optional[CarbonFootprint] = None,
    ) -> GreenwashingReport:
        """
        Analyze ESG disclosures for greenwashing indicators.
        
        Args:
            report: Parsed ESG report
            footprint: Parsed carbon footprint data
            
        Returns:
            GreenwashingReport with all findings
        """
        gw_report = GreenwashingReport(
            company_name=report.company_name if report else "Unknown",
        )
        
        # Run all detection checks
        if report:
            self._check_vague_commitments(report, gw_report)
            self._check_missing_baselines(report, gw_report)
            self._check_cherry_picked_scopes(report, footprint, gw_report)
            self._check_no_verification(report, gw_report)
            self._check_aspirational_only(report, gw_report)
            self._check_greenwashing_language(report, gw_report)
            self._check_selective_disclosure(report, footprint, gw_report)
            self._check_inconsistent_data(report, footprint, gw_report)
        
        if footprint:
            self._check_unverifiable_offsets(footprint, gw_report)
            self._check_offset_overreliance(footprint, gw_report)
            self._check_misleading_metrics(footprint, gw_report)
            self._check_missing_scope3(footprint, gw_report)
        
        # Calculate scores
        self._calculate_scores(gw_report)
        
        # Generate summary
        self._generate_summary(gw_report)
        
        return gw_report

    def _check_vague_commitments(self, report: ESGReport, gw_report: GreenwashingReport):
        """Check for vague commitments without specific, measurable targets."""
        for commitment in report.commitments:
            desc = commitment.description.lower()
            
            for pattern, issue in self.VAGUE_PATTERNS:
                if re.search(pattern, desc, re.IGNORECASE):
                    # Check if backed by specific data
                    has_specific_target = any(
                        t.reduction_percent > 0 and t.target_year > 0
                        for t in report.targets
                    )
                    
                    if not has_specific_target:
                        gw_report.findings.append(GreenwashingFinding(
                            flag=GreenwashingFlag.VAGUE_COMMITMENT,
                            severity=Severity.MEDIUM,
                            title=f"Vague Commitment: {commitment.title}",
                            description=f"{issue}. Commitment: '{commitment.description[:150]}'",
                            evidence="No specific, measurable target backs this commitment",
                            recommendation="Add specific reduction targets with base year, target year, and interim milestones",
                            source_text=commitment.description[:200],
                            confidence=0.7,
                        ))
                        break

    def _check_missing_baselines(self, report: ESGReport, gw_report: GreenwashingReport):
        """Check for targets without baseline emissions data."""
        if not report.targets:
            return
        
        for target in report.targets:
            if target.reduction_percent > 0 and target.baseline_emissions == 0:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.MISSING_BASELINE,
                    severity=Severity.HIGH,
                    title="Missing Baseline Emissions",
                    description=(
                        f"Target to reduce by {target.reduction_percent}% lacks baseline emissions data. "
                        f"Without a baseline, progress cannot be verified."
                    ),
                    evidence=f"Target: {target.description}",
                    recommendation="Disclose base year and absolute emissions for the base year",
                    confidence=0.9,
                ))

    def _check_cherry_picked_scopes(
        self,
        report: ESGReport,
        footprint: Optional[CarbonFootprint],
        gw_report: GreenwashingReport,
    ):
        """Check for cherry-picked emissions scopes."""
        has_scope1 = False
        has_scope2 = False
        has_scope3 = False
        
        if report.emissions:
            has_scope1 = any(e.scope.value == "scope_1" for e in report.emissions)
            has_scope2 = any("scope_2" in e.scope.value for e in report.emissions)
            has_scope3 = any(e.scope.value == "scope_3" for e in report.emissions)
        elif footprint:
            has_scope1 = footprint.scope_1_tco2e > 0
            has_scope2 = footprint.scope_2_location_tco2e > 0 or footprint.scope_2_market_tco2e > 0
            has_scope3 = footprint.scope_3_tco2e > 0
        
        # Reporting only Scope 1+2 while claiming overall reduction
        if has_scope1 and has_scope2 and not has_scope3:
            # Check if there are any reduction claims
            has_reduction_claims = any(
                t.reduction_percent > 0 for t in report.targets
            ) if report.targets else False
            
            if has_reduction_claims:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.CHERRY_PICKED_SCOPE,
                    severity=Severity.HIGH,
                    title="Cherry-Picked Emissions Scopes",
                    description=(
                        "Reports Scope 1 & 2 emissions but omits Scope 3 value chain emissions. "
                        "Scope 3 typically represents 70-90% of total emissions for most companies."
                    ),
                    evidence="Reduction claims based on incomplete emissions picture",
                    recommendation="Report all three scopes, especially Scope 3 which dominates total emissions",
                    confidence=0.85,
                ))

    def _check_no_verification(self, report: ESGReport, gw_report: GreenwashingReport):
        """Check for lack of third-party verification."""
        if not report.emissions:
            return
        
        verified = [e for e in report.emissions if e.verification_status == "verified"]
        total = len(report.emissions)
        
        if total > 0 and len(verified) == 0:
            gw_report.findings.append(GreenwashingFinding(
                flag=GreenwashingFlag.NO_THIRD_PARTY,
                severity=Severity.HIGH,
                title="No Third-Party Verification",
                description=(
                    f"None of the {total} emissions records have third-party verification. "
                    "Self-reported data without independent assurance has low credibility."
                ),
                recommendation="Obtain limited or reasonable assurance from accredited verifiers (ISO 14064-3)",
                confidence=0.9,
            ))
        elif total > 0 and len(verified) < total:
            pct = len(verified) / total * 100
            if pct < 50:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.NO_THIRD_PARTY,
                    severity=Severity.MEDIUM,
                    title="Partial Verification Only",
                    description=f"Only {len(verified)}/{total} ({pct:.0f}%) emissions records are verified",
                    recommendation="Verify all material emissions data with independent third party",
                    confidence=0.8,
                ))

    def _check_aspirational_only(self, report: ESGReport, gw_report: GreenwashingReport):
        """Check for aspirational targets without actionable plans."""
        for target in report.targets:
            if target.net_zero and target.target_year > 2040:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.ASPIRATIONAL_ONLY,
                    severity=Severity.MEDIUM,
                    title="Distant Net-Zero Target",
                    description=(
                        f"Net-zero target of {target.target_year} is over 15 years away. "
                        "Long-dated targets without near-term milestones are often aspirational."
                    ),
                    evidence=f"Target: {target.description}",
                    recommendation="Set near-term interim targets (2025, 2030) with annual reduction milestones",
                    confidence=0.7,
                ))
            
            if target.reduction_percent > 0 and target.target_year == 0:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.ASPIRATIONAL_ONLY,
                    severity=Severity.HIGH,
                    title="Target Without Timeline",
                    description=f"Reduction target of {target.reduction_percent}% has no specified target year",
                    recommendation="Set a clear target year with interim milestones",
                    confidence=0.85,
                ))

    def _check_greenwashing_language(self, report: ESGReport, gw_report: GreenwashingReport):
        """Check for greenwashing marketing language."""
        text = report.raw_text.lower() if report.raw_text else ""
        
        for pattern, issue in self.GREENWASHING_LANGUAGE:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.GREENWASHING_LANGUAGE,
                    severity=Severity.LOW,
                    title=f"Greenwashing Language: {matches[0]}",
                    description=issue,
                    evidence=f"Found {len(matches)} instance(s) of '{matches[0]}'",
                    recommendation="Replace marketing language with specific, verifiable claims",
                    confidence=0.6,
                ))

    def _check_selective_disclosure(
        self,
        report: ESGReport,
        footprint: Optional[CarbonFootprint],
        gw_report: GreenwashingReport,
    ):
        """Check for selective disclosure patterns."""
        # Highlighting good news while hiding bad
        if footprint:
            # Companies that report renewable % but not absolute emissions
            if footprint.renewable_energy_pct > 50 and footprint.total_emissions_tco2e == 0:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.SELECTIVE_DISCLOSURE,
                    severity=Severity.HIGH,
                    title="Selective Disclosure Pattern",
                    description=(
                        f"Reports {footprint.renewable_energy_pct}% renewable energy but "
                        "does not disclose absolute emissions. Selective positive metrics "
                        "without comprehensive data is a greenwashing indicator."
                    ),
                    recommendation="Disclose absolute emissions alongside intensity/renewable metrics",
                    confidence=0.75,
                ))

    def _check_inconsistent_data(
        self,
        report: ESGReport,
        footprint: Optional[CarbonFootprint],
        gw_report: GreenwashingReport,
    ):
        """Check for inconsistencies between claims and data."""
        if not (report and footprint):
            return
        
        # Claims of reduction but emissions increasing
        if report.targets and footprint.total_emissions_tco2e > 0:
            reduction_targets = [t for t in report.targets if t.reduction_percent > 0]
            if reduction_targets and footprint.carbon_intensity_per_revenue > 0:
                # If intensity is very high despite claims
                if footprint.carbon_intensity_per_revenue > 1000:
                    gw_report.findings.append(GreenwashingFinding(
                        flag=GreenwashingFlag.INCONSISTENT_DATA,
                        severity=Severity.MEDIUM,
                        title="Claims vs. Data Inconsistency",
                        description=(
                            "Claims emission reduction targets while maintaining high carbon intensity. "
                            "Current intensity suggests targets may not be on track."
                        ),
                        recommendation="Provide year-over-year progress data with clear trajectory",
                        confidence=0.6,
                    ))

    def _check_unverifiable_offsets(self, footprint: CarbonFootprint, gw_report: GreenwashingReport):
        """Check for unverifiable carbon offsets."""
        for offset in footprint.offsets:
            if not offset.retired:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.UNVERIFIABLE_OFFSET,
                    severity=Severity.HIGH,
                    title="Unverified Offset Credits",
                    description=(
                        f"Purchased {offset.credits_tco2e:,.0f} tCO2e in offset credits "
                        "that are not confirmed as retired. Purchased ≠ retired."
                    ),
                    evidence=f"Standard: {offset.standard.value}",
                    recommendation="Ensure all offset credits are retired with registry confirmation",
                    confidence=0.8,
                ))
            
            if offset.standard == OffsetStandard.CUSTOM:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.UNVERIFIABLE_OFFSET,
                    severity=Severity.HIGH,
                    title="Non-Standard Offset Credits",
                    description="Using custom/non-standard offset credits that lack independent verification",
                    recommendation="Use recognized standards: Gold Standard, VCS, or CDM",
                    confidence=0.75,
                ))

    def _check_offset_overreliance(self, footprint: CarbonFootprint, gw_report: GreenwashingReport):
        """Check for over-reliance on offsets vs. actual emission reductions."""
        if footprint.total_offsets_tco2e > 0 and footprint.total_emissions_tco2e > 0:
            ratio = footprint.total_offsets_tco2e / footprint.total_emissions_tco2e
            
            if ratio > 0.8:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.OFFSET_OVERRELIANCE,
                    severity=Severity.CRITICAL,
                    title="Extreme Offset Reliance",
                    description=(
                        f"Offsets cover {ratio:.0%} of total emissions. "
                        "This is 'offsetting' rather than 'reducing' emissions."
                    ),
                    evidence=f"Offsets: {footprint.total_offsets_tco2e:,.0f} tCO2e, Total: {footprint.total_emissions_tco2e:,.0f} tCO2e",
                    recommendation="Prioritize actual emission reductions over offset purchases. Limit offsets to residual emissions only.",
                    confidence=0.9,
                ))
            elif ratio > 0.5:
                gw_report.findings.append(GreenwashingFinding(
                    flag=GreenwashingFlag.OFFSET_OVERRELIANCE,
                    severity=Severity.HIGH,
                    title="High Offset Reliance",
                    description=(
                        f"Offsets cover {ratio:.0%} of total emissions. "
                        "Excessive offset use can mask lack of real emission reductions."
                    ),
                    recommendation="Reduce offset reliance and focus on operational emission reductions",
                    confidence=0.8,
                ))

    def _check_misleading_metrics(self, footprint: CarbonFootprint, gw_report: GreenwashingReport):
        """Check for misleading intensity metrics."""
        if footprint.carbon_intensity_per_revenue > 0 and footprint.total_emissions_tco2e > 0:
            # If intensity is improving but absolute is growing
            # This is a known greenwashing tactic: "emissions intensity decreased"
            # while absolute emissions increased due to growth
            pass  # Would need year-over-year data to fully check
        
        # Check if renewable % is high but absolute energy is also very high
        if footprint.renewable_energy_pct > 80 and footprint.total_energy_mwh > 1_000_000:
            gw_report.findings.append(GreenwashingFinding(
                flag=GreenwashingFlag.MISLEADING_METRIC,
                severity=Severity.LOW,
                title="High Renewable % with High Total Consumption",
                description=(
                    f"Claims {footprint.renewable_energy_pct}% renewable while consuming "
                    f"{footprint.total_energy_mwh:,.0f} MWh total. "
                    "High renewable percentage doesn't negate high absolute consumption."
                ),
                recommendation="Disclose both percentage and absolute figures, and energy efficiency measures",
                confidence=0.5,
            ))

    def _check_missing_scope3(self, footprint: CarbonFootprint, gw_report: GreenwashingReport):
        """Check for missing Scope 3 emissions reporting."""
        if footprint.scope_1_tco2e > 0 and footprint.scope_3_tco2e == 0:
            gw_report.findings.append(GreenwashingFinding(
                flag=GreenwashingFlag.MISSING_SCOPE_3,
                severity=Severity.HIGH,
                title="Missing Scope 3 Emissions",
                description=(
                    "Scope 3 value chain emissions not reported. "
                    "For most companies, Scope 3 represents the majority of total emissions. "
                    "Omitting Scope 3 significantly understates carbon footprint."
                ),
                recommendation="Conduct Scope 3 screening and report material categories (especially purchased goods, transportation)",
                confidence=0.9,
            ))

    def _calculate_scores(self, gw_report: GreenwashingReport):
        """Calculate overall scores from findings."""
        # Count by severity
        for finding in gw_report.findings:
            if finding.severity == Severity.CRITICAL:
                gw_report.critical_count += 1
            elif finding.severity == Severity.HIGH:
                gw_report.high_count += 1
            elif finding.severity == Severity.MEDIUM:
                gw_report.medium_count += 1
            elif finding.severity == Severity.LOW:
                gw_report.low_count += 1
        
        # Calculate risk score
        severity_weights = {
            Severity.CRITICAL: 25,
            Severity.HIGH: 15,
            Severity.MEDIUM: 8,
            Severity.LOW: 3,
            Severity.INFO: 1,
        }
        
        raw_score = sum(
            severity_weights.get(f.severity, 0) * f.confidence
            for f in gw_report.findings
        )
        
        # Normalize to 0-100
        gw_report.overall_risk_score = min(raw_score, 100)
        
        # Sub-scores
        claim_flags = {GreenwashingFlag.VAGUE_COMMITMENT, GreenwashingFlag.INCONSISTENT_DATA,
                       GreenwashingFlag.GREENWASHING_LANGUAGE}
        transparency_flags = {GreenwashingFlag.NO_THIRD_PARTY, GreenwashingFlag.SELECTIVE_DISCLOSURE,
                              GreenwashingFlag.MISSING_SCOPE_3}
        accountability_flags = {GreenwashingFlag.MISSING_BASELINE, GreenwashingFlag.ASPIRATIONAL_ONLY,
                                GreenwashingFlag.UNVERIFIABLE_OFFSET, GreenwashingFlag.OFFSET_OVERRELIANCE}
        
        def calc_sub_score(flags):
            findings = [f for f in gw_report.findings if f.flag in flags]
            if not findings:
                return 80.0  # Default good score when no issues found
            return max(0, 100 - sum(severity_weights.get(f.severity, 0) * f.confidence for f in findings))
        
        gw_report.claims_vs_data_score = calc_sub_score(claim_flags)
        gw_report.transparency_score = calc_sub_score(transparency_flags)
        gw_report.accountability_score = calc_sub_score(accountability_flags)

    def _generate_summary(self, gw_report: GreenwashingReport):
        """Generate executive summary of greenwashing analysis."""
        n_findings = len(gw_report.findings)
        
        if n_findings == 0:
            gw_report.summary = "No greenwashing indicators detected. ESG disclosures appear credible."
            gw_report.overall_risk_score = 0
            return
        
        risk_label = (
            "CRITICAL" if gw_report.overall_risk_score >= 80
            else "HIGH" if gw_report.overall_risk_score >= 60
            else "MEDIUM" if gw_report.overall_risk_score >= 40
            else "LOW" if gw_report.overall_risk_score >= 20
            else "MINIMAL"
        )
        
        gw_report.summary = (
            f"Greenwashing Risk: {risk_label} ({gw_report.overall_risk_score:.0f}/100)\n"
            f"Found {n_findings} issue(s): "
            f"{gw_report.critical_count} critical, "
            f"{gw_report.high_count} high, "
            f"{gw_report.medium_count} medium, "
            f"{gw_report.low_count} low\n"
            f"Claims vs Data: {gw_report.claims_vs_data_score:.0f}/100 | "
            f"Transparency: {gw_report.transparency_score:.0f}/100 | "
            f"Accountability: {gw_report.accountability_score:.0f}/100"
        )
        
        gw_report.detailed_analysis = "\n\n".join(
            f"[{f.severity.value.upper()}] {f.title}\n{f.description}\n→ {f.recommendation}"
            for f in gw_report.findings
        )
