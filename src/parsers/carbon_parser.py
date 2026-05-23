"""
Carbon Footprint Parser — Parse carbon footprint and energy data.

Handles carbon footprint reports, energy consumption data,
renewable energy certificates, and carbon offset credit data.
"""

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class EnergySource(Enum):
    COAL = "coal"
    NATURAL_GAS = "natural_gas"
    OIL = "oil"
    NUCLEAR = "nuclear"
    SOLAR = "solar"
    WIND = "wind"
    HYDRO = "hydro"
    BIOMASS = "biomass"
    GEOTHERMAL = "geothermal"
    GRID_MIX = "grid_mix"
    OTHER = "other"


class OffsetStandard(Enum):
    GOLD_STANDARD = "gold_standard"
    VCS = "vcs"
    CDM = "cdm"
    CAR = "car"
    ACR = "acr"
    PLAN_VIVO = "plan_vivo"
    CUSTOM = "custom"


@dataclass
class EnergyRecord:
    """Energy consumption record."""
    source: EnergySource
    consumption_mwh: float
    year: int
    unit: str = "MWh"
    renewable: bool = False
    source_text: str = ""


@dataclass
class OffsetCredit:
    """Carbon offset credit."""
    project_name: str = ""
    standard: OffsetStandard = OffsetStandard.CUSTOM
    credits_tco2e: float = 0.0
    vintage_year: int = 0
    project_type: str = ""
    registry_id: str = ""
    retired: bool = False
    price_per_ton: float = 0.0


@dataclass
class CarbonFootprint:
    """Complete carbon footprint analysis."""
    entity_name: str = ""
    year: int = 0
    
    # Emissions breakdown
    scope_1_tco2e: float = 0.0
    scope_2_location_tco2e: float = 0.0
    scope_2_market_tco2e: float = 0.0
    scope_3_tco2e: float = 0.0
    total_emissions_tco2e: float = 0.0
    
    # Scope 1 breakdown
    scope_1_breakdown: dict[str, float] = field(default_factory=dict)
    
    # Scope 3 categories (GHG Protocol)
    scope_3_categories: dict[str, float] = field(default_factory=dict)
    
    # Energy
    energy_records: list[EnergyRecord] = field(default_factory=list)
    total_energy_mwh: float = 0.0
    renewable_energy_pct: float = 0.0
    energy_intensity: float = 0.0
    
    # Offsets
    offsets: list[OffsetCredit] = field(default_factory=list)
    total_offsets_tco2e: float = 0.0
    
    # Carbon intensity
    carbon_intensity_per_revenue: float = 0.0
    carbon_intensity_per_employee: float = 0.0
    carbon_intensity_per_unit: float = 0.0
    
    # Metadata
    methodology: str = ""
    emission_factors_source: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


class CarbonParser:
    """
    Parse carbon footprint data from various sources.
    
    Handles carbon footprint reports, energy consumption data,
    renewable energy certificates, and offset credit registries.
    """

    # Energy source patterns
    ENERGY_PATTERNS = {
        EnergySource.COAL: [r"\bcoal\b", r"hard\s+coal", r"lignite", r"anthracite"],
        EnergySource.NATURAL_GAS: [r"natural\s+gas", r"\bng\b", r"gas[\s-]*fired"],
        EnergySource.OIL: [r"\boil\b", r"petroleum", r"diesel", r"fuel\s+oil", r"gasoline", r"petrol"],
        EnergySource.NUCLEAR: [r"\bnuclear\b", r"atomic"],
        EnergySource.SOLAR: [r"\bsolar\b", r"photovoltaic", r"\bpv\b"],
        EnergySource.WIND: [r"\bwind\b", r"onshore\s+wind", r"offshore\s+wind"],
        EnergySource.HYDRO: [r"\bhydro\b", r"hydropower", r"hydroelectric"],
        EnergySource.BIOMASS: [r"\bbiomass\b", r"biogas", r"biofuel"],
        EnergySource.GEOTHERMAL: [r"geothermal"],
    }

    # Scope 3 categories
    SCOPE_3_CATEGORIES = {
        "1_purchased_goods": ["purchased goods", "raw materials", "inputs"],
        "2_capital_goods": ["capital goods", "capital equipment"],
        "3_fuel_energy": ["fuel and energy", "upstream energy"],
        "4_upstream_transport": ["upstream transportation", "inbound logistics"],
        "5_waste": ["waste", "disposal", "wastewater"],
        "6_business_travel": ["business travel", "air travel"],
        "7_employee_commuting": ["employee commuting", "staff travel"],
        "8_upstream_leased": ["upstream leased assets"],
        "9_downstream_transport": ["downstream transportation", "outbound logistics"],
        "10_processing": ["processing of sold products", "use of sold products"],
        "11_use_of_products": ["use of sold products", "product use"],
        "12_end_of_life": ["end-of-life", "disposal of sold products"],
        "13_downstream_leased": ["downstream leased assets"],
        "14_franchises": ["franchises", "franchise"],
        "15_investments": ["investments", "financed emissions"],
    }

    def parse(self, text: str, entity_name: str = "") -> CarbonFootprint:
        """
        Parse carbon footprint data from text.
        
        Args:
            text: Raw text content of carbon footprint report
            entity_name: Entity name (auto-detected if empty)
            
        Returns:
            CarbonFootprint with extracted structured data
        """
        footprint = CarbonFootprint(
            entity_name=entity_name or self._extract_entity_name(text),
            year=self._extract_year(text),
        )
        
        # Extract emissions
        footprint.scope_1_tco2e = self._extract_scope_emissions(text, "scope 1")
        footprint.scope_2_location_tco2e = self._extract_scope_emissions(text, "scope 2 location")
        footprint.scope_2_market_tco2e = self._extract_scope_emissions(text, "scope 2 market")
        footprint.scope_3_tco2e = self._extract_scope_emissions(text, "scope 3")
        
        # If no location/market split found for scope 2
        if footprint.scope_2_location_tco2e == 0 and footprint.scope_2_market_tco2e == 0:
            footprint.scope_2_location_tco2e = self._extract_scope_emissions(text, "scope 2")
        
        # Calculate total
        s2 = max(footprint.scope_2_location_tco2e, footprint.scope_2_market_tco2e)
        footprint.total_emissions_tco2e = (
            footprint.scope_1_tco2e + s2 + footprint.scope_3_tco2e
        )
        
        # Extract Scope 1 breakdown
        footprint.scope_1_breakdown = self._extract_scope1_breakdown(text)
        
        # Extract Scope 3 categories
        footprint.scope_3_categories = self._extract_scope3_categories(text)
        
        # Extract energy data
        footprint.energy_records = self._extract_energy(text)
        footprint.total_energy_mwh = sum(r.consumption_mwh for r in footprint.energy_records)
        footprint.renewable_energy_pct = self._extract_renewable_pct(text)
        
        # Extract offsets
        footprint.offsets = self._extract_offsets(text)
        footprint.total_offsets_tco2e = sum(o.credits_tco2e for o in footprint.offsets)
        
        # Extract intensities
        footprint.carbon_intensity_per_revenue = self._extract_intensity(text, "revenue")
        footprint.carbon_intensity_per_employee = self._extract_intensity(text, "employee")
        
        # Extract methodology
        footprint.methodology = self._extract_methodology(text)
        footprint.emission_factors_source = self._extract_emission_factors(text)
        
        return footprint

    def _extract_entity_name(self, text: str) -> str:
        """Extract entity/company name."""
        match = re.search(
            r"(?:^|\n)\s*([A-Z][A-Za-z\s&,]+(?:Inc|Corp|Ltd|PLC|GmbH|SA|NV|AG)\.?)\s*\n",
            text[:5000], re.IGNORECASE | re.MULTILINE,
        )
        return match.group(1).strip() if match else "Unknown Entity"

    def _extract_year(self, text: str) -> int:
        """Extract reporting year."""
        patterns = [
            r"(?:reporting|fiscal)\s+year[\s:]*(\d{4})",
            r"(?:calendar|fiscal)\s+year\s+(\d{4})",
            r"FY\s*(\d{4})",
        ]
        for pattern in patterns:
            match = re.search(pattern, text[:5000], re.IGNORECASE)
            if match:
                year = int(match.group(1))
                if 2015 <= year <= 2030:
                    return year
        
        years = [int(y) for y in re.findall(r"\b(20[0-9]{2})\b", text[:10000])]
        valid = [y for y in years if 2015 <= y <= 2030]
        return max(valid, default=0) if valid else 0

    def _extract_scope_emissions(self, text: str, scope: str) -> float:
        """Extract emissions for a specific scope."""
        scope_lower = scope.lower()
        text_lower = text.lower()
        
        patterns = []
        if "scope 1" in scope_lower:
            patterns = [
                r"scope\s*1[:\s]+([\d,.]+)\s*(?:mt|million\s*tonnes?|t)?\s*co[2₂]e?",
                r"direct\s+emissions[:\s]+([\d,.]+)",
            ]
        elif "scope 2" in scope_lower and "location" in scope_lower:
            patterns = [
                r"scope\s*2\s*(?:\(location[\s-]*based\))[:\s]+([\d,.]+)",
                r"location[\s-]*based\s+scope\s*2[:\s]+([\d,.]+)",
            ]
        elif "scope 2" in scope_lower and "market" in scope_lower:
            patterns = [
                r"scope\s*2\s*(?:\(market[\s-]*based\))[:\s]+([\d,.]+)",
                r"market[\s-]*based\s+scope\s*2[:\s]+([\d,.]+)",
            ]
        elif "scope 2" in scope_lower:
            patterns = [
                r"scope\s*2[:\s]+([\d,.]+)\s*(?:mt|million\s*tonnes?|t)?\s*co[2₂]e?",
                r"indirect\s+(?:electricity|energy)\s+emissions[:\s]+([\d,.]+)",
            ]
        elif "scope 3" in scope_lower:
            patterns = [
                r"scope\s*3[:\s]+([\d,.]+)\s*(?:mt|million\s*tonnes?|t)?\s*co[2₂]e?",
                r"value\s+chain\s+emissions[:\s]+([\d,.]+)",
            ]
        
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                try:
                    value = float(match.group(1).replace(",", ""))
                    context = text_lower[max(0, match.start()-50):match.end()+50]
                    if "million" in context or "mt" in context:
                        value *= 1_000_000
                    elif "kt" in context:
                        value *= 1_000
                    return value
                except ValueError:
                    continue
        return 0.0

    def _extract_scope1_breakdown(self, text: str) -> dict[str, float]:
        """Extract Scope 1 emissions breakdown by source."""
        breakdown: dict[str, float] = {}
        text_lower = text.lower()
        
        sources = {
            "stationary_combustion": ["stationary combustion", "stationary sources"],
            "mobile_combustion": ["mobile combustion", "fleet", "vehicles"],
            "process_emissions": ["process emissions", "industrial processes"],
            "fugitive_emissions": ["fugitive emissions", "leakage", "refrigerants"],
        }
        
        for category, keywords in sources.items():
            for keyword in keywords:
                idx = text_lower.find(keyword)
                if idx >= 0:
                    # Look for numbers near this keyword
                    nearby = text_lower[idx:idx+200]
                    num_match = re.search(r"([\d,.]+)\s*(?:t|tonnes?|mt)\s*co[2₂]e?", nearby)
                    if num_match:
                        try:
                            value = float(num_match.group(1).replace(",", ""))
                            breakdown[category] = value
                        except ValueError:
                            pass
                    break
        
        return breakdown

    def _extract_scope3_categories(self, text: str) -> dict[str, float]:
        """Extract Scope 3 emissions by GHG Protocol category."""
        categories: dict[str, float] = {}
        text_lower = text.lower()
        
        for category, keywords in self.SCOPE_3_CATEGORIES.items():
            for keyword in keywords:
                idx = text_lower.find(keyword)
                if idx >= 0:
                    nearby = text_lower[idx:idx+300]
                    num_match = re.search(r"([\d,.]+)\s*(?:t|tonnes?|mt)\s*co[2₂]e?", nearby)
                    if num_match:
                        try:
                            value = float(num_match.group(1).replace(",", ""))
                            categories[category] = value
                        except ValueError:
                            pass
                    break
        
        return categories

    def _extract_energy(self, text: str) -> list[EnergyRecord]:
        """Extract energy consumption records."""
        records = []
        text_lower = text.lower()
        
        for source, patterns in self.ENERGY_PATTERNS.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text_lower)
                for match in matches:
                    # Look for consumption value nearby
                    nearby = text_lower[match.start():match.start()+200]
                    num_match = re.search(r"([\d,.]+)\s*(mwh|gwh|twh|kwh|tj|pj|gj)", nearby)
                    if num_match:
                        try:
                            value = float(num_match.group(1).replace(",", ""))
                            unit = num_match.group(2).upper()
                            
                            # Convert to MWh
                            conversions = {
                                "KWH": 0.001, "MWH": 1, "GWH": 1000,
                                "TWH": 1_000_000, "GJ": 0.2778,
                                "TJ": 277.8, "PJ": 277_800,
                            }
                            value *= conversions.get(unit, 1)
                            
                            renewable = source in [
                                EnergySource.SOLAR, EnergySource.WIND,
                                EnergySource.HYDRO, EnergySource.GEOTHERMAL,
                            ]
                            
                            records.append(EnergyRecord(
                                source=source,
                                consumption_mwh=value,
                                year=self._extract_year(text),
                                unit=unit,
                                renewable=renewable,
                                source_text=match.group(0),
                            ))
                        except ValueError:
                            pass
        
        return records

    def _extract_renewable_pct(self, text: str) -> float:
        """Extract renewable energy percentage."""
        patterns = [
            r"([\d.]+)\s*%\s+(?:of\s+)?(?:our\s+)?(?:electricity|energy)\s+(?:is\s+)?(?:from\s+)?renewable",
            r"renewable\s+(?:electricity|energy)[:\s]+([\d.]+)\s*%",
            r"([\d.]+)\s*%\s+renewable",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                try:
                    return float(match.group(1))
                except ValueError:
                    continue
        return 0.0

    def _extract_offsets(self, text: str) -> list[OffsetCredit]:
        """Extract carbon offset credits."""
        offsets = []
        text_lower = text.lower()
        
        # Look for offset mentions
        offset_patterns = [
            r"([\d,.]+)\s*(?:t|tonnes?|tons?)\s+(?:of\s+)?co[2₂]e?\s+(?:in\s+)?(?:carbon\s+)?offsets?",
            r"carbon\s+(?:offset|credit)s?[:\s]+([\d,.]+)",
            r"(?:purchased|retired|cancelled)\s+([\d,.]+)\s*(?:t|tonnes?)",
        ]
        
        for pattern in offset_patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                try:
                    value = float(match.group(1).replace(",", ""))
                    
                    # Detect standard
                    standard = OffsetStandard.CUSTOM
                    nearby = text_lower[max(0, match.start()-100):match.end()+100]
                    if "gold standard" in nearby:
                        standard = OffsetStandard.GOLD_STANDARD
                    elif "vcs" in nearby or "verra" in nearby:
                        standard = OffsetStandard.VCS
                    elif "cdm" in nearby:
                        standard = OffsetStandard.CDM
                    
                    # Check if retired
                    retired = "retired" in nearby or "cancelled" in nearby
                    
                    offsets.append(OffsetCredit(
                        credits_tco2e=value,
                        standard=standard,
                        retired=retired,
                    ))
                except ValueError:
                    continue
        
        return offsets

    def _extract_intensity(self, text: str, metric: str) -> float:
        """Extract carbon intensity metric."""
        patterns = {
            "revenue": [
                r"([\d.]+)\s*(?:kg|t|tonnes?)\s+co[2₂]e?\s+(?:per|/)\s+(?:\$|€|£)?[\d.]+\s*(?:million|billion)?\s*(?:revenue|sales)",
                r"(?:carbon|emission)s?\s+intensity[:\s]+([\d.]+)",
            ],
            "employee": [
                r"([\d.]+)\s*(?:kg|t|tonnes?)\s+co[2₂]e?\s+(?:per|/)\s+(?:employee|fte|worker)",
                r"([\d.]+)\s*(?:t|tonnes?)\s+co[2₂]e?\s+per\s+(?:employee|fte)",
            ],
        }
        
        for pattern in patterns.get(metric, []):
            match = re.search(pattern, text.lower())
            if match:
                try:
                    return float(match.group(1))
                except ValueError:
                    continue
        return 0.0

    def _extract_methodology(self, text: str) -> str:
        """Extract GHG accounting methodology."""
        methodologies = [
            "GHG Protocol Corporate Standard",
            "GHG Protocol",
            "ISO 14064",
            "WRI/WBCSD",
            "PCAF",
        ]
        
        text_lower = text.lower()
        for method in methodologies:
            if method.lower() in text_lower:
                return method
        return ""

    def _extract_emission_factors(self, text: str) -> str:
        """Extract emission factors source."""
        sources = [
            "EPA eGRID", "DEFRA", "BEIS", "IEA",
            "IPCC", "Ecoinvent", "ecoinvent",
        ]
        
        text_lower = text.lower()
        for source in sources:
            if source.lower() in text_lower:
                return source
        return ""
