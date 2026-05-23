"""ESG Report Parser — Extract structured data from ESG disclosures."""

import re
from dataclasses import dataclass, field


@dataclass
class ESGData:
    company: str
    year: int
    scope1_emissions: float = 0.0
    scope2_emissions: float = 0.0
    scope3_emissions: float = 0.0
    total_emissions: float = 0.0
    renewable_energy_pct: float = 0.0
    net_zero_target_year: int = 0
    science_based_target: bool = False
    carbon_offsets: float = 0.0
    certifications: list = field(default_factory=list)
    commitments: list = field(default_factory=list)
    methodology: str = ""
    raw_text: str = ""


class ESGParser:
    """Parse ESG reports and sustainability disclosures."""

    def parse(self, text: str, metadata: dict = None) -> ESGData:
        """Extract structured ESG data from report text."""
        metadata = metadata or {}
        return ESGData(
            company=metadata.get("company", "Unknown"),
            year=metadata.get("year", 2024),
            scope1_emissions=self._extract_emissions(text, "scope 1"),
            scope2_emissions=self._extract_emissions(text, "scope 2"),
            scope3_emissions=self._extract_emissions(text, "scope 3"),
            total_emissions=self._extract_total(text),
            renewable_energy_pct=self._extract_pct(text, ["renewable", "clean energy"]),
            net_zero_target_year=self._extract_target_year(text),
            science_based_target=self._check_sbti(text),
            carbon_offsets=self._extract_offsets(text),
            certifications=self._extract_list(text, ["ISO 14001", "SBTi", "CDP", "TCFD"]),
            commitments=self._extract_commitments(text),
            methodology=self._extract_methodology(text),
            raw_text=text[:5000],
        )

    def _extract_emissions(self, text, scope):
        pattern = rf"{scope}.*?(\d+[,.]?\d*)\s*(?:Mt|tCO2e|tonnes)"
        match = re.search(pattern, text, re.IGNORECASE)
        return float(match.group(1).replace(",", "")) if match else 0.0

    def _extract_total(self, text):
        patterns = [r"total.*(\d+[,.]?\d*).*(?:Mt|tCO2e)", r"emissions.*(\d+[,.]?\d*).*(?:Mt|tCO2e)"]
        for p in patterns:
            match = re.search(p, text, re.IGNORECASE)
            if match:
                return float(match.group(1).replace(",", ""))
        return 0.0

    def _extract_pct(self, text, keywords):
        for kw in keywords:
            match = re.search(rf"{kw}.*?(\d+(?:\.\d+)?)\s*%", text, re.IGNORECASE)
            if match:
                return float(match.group(1))
        return 0.0

    def _extract_target_year(self, text):
        match = re.search(r"net.?zero.*?(\d{{4}})", text, re.IGNORECASE)
        return int(match.group(1)) if match else 0

    def _check_sbti(self, text):
        return bool(re.search(r"science.?based.?target", text, re.IGNORECASE))

    def _extract_offsets(self, text):
        match = re.search(r"offset.*?(\d+[,.]?\d*).*(?:tCO2e|tonnes)", text, re.IGNORECASE)
        return float(match.group(1).replace(",", "")) if match else 0.0

    def _extract_list(self, text, items):
        return [item for item in items if re.search(item, text, re.IGNORECASE)]

    def _extract_commitments(self, text):
        commitments = []
        patterns = [r"commit(?:ted|ment).*?\.", r"pledge.*?\.", r"target.*?\."]
        for p in patterns:
            matches = re.findall(p, text, re.IGNORECASE)
            commitments.extend(matches[:3])
        return commitments

    def _extract_methodology(self, text):
        for m in ["GHG Protocol", "ISO 14064", "SBTi", "TCFD"]:
            if re.search(m, text, re.IGNORECASE):
                return m
        return "Not specified"
