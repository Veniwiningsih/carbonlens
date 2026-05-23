"""
ESG Knowledge Base — Reference data for ESG analysis.

Contains regulatory frameworks, industry benchmarks, emission factors,
and reference targets for ESG compliance checking and benchmarking.
"""

from dataclasses import dataclass, field
from typing import Any


# ═══════════════════════════════════════════════════════════════════════════════
# CSRD — Corporate Sustainability Reporting Directive
# ═══════════════════════════════════════════════════════════════════════════════

CSRD_ARTICLES = {
    "Article 1": {
        "title": "Subject matter",
        "description": "Establishes rules on sustainability reporting for companies",
        "mandatory": True,
    },
    "Article 2": {
        "title": "Scope",
        "description": "Large companies, listed SMEs, and non-EU companies with significant EU activity",
        "mandatory": True,
    },
    "Article 3": {
        "title": "Definitions",
        "description": "Key definitions including sustainability matters, double materiality",
        "mandatory": True,
    },
    "Article 4": {
        "title": "Sustainability reporting standards",
        "description": "Companies shall report according to ESRS standards",
        "mandatory": True,
    },
    "Article 5": {
        "title": "Adoption of sustainability reporting standards",
        "description": "Commission empowered to adopt delegated acts for ESRS",
        "mandatory": True,
    },
    "Article 6": {
        "title": "Reporting requirements",
        "description": "Information to be reported on sustainability matters",
        "mandatory": True,
    },
    "Article 7": {
        "title": "Filing and publication",
        "description": "Sustainability information must be part of management report",
        "mandatory": True,
    },
    "Article 8": {
        "title": "Assurance",
        "description": "Sustainability reporting subject to assurance (limited, then reasonable)",
        "mandatory": True,
    },
    "Article 9": {
        "title": "Delegated acts",
        "description": "Commission may adopt delegated acts for SMEs and third-country companies",
        "mandatory": False,
    },
    "Article 10": {
        "title": "Review",
        "description": "Commission shall review by 2028 and every 3 years",
        "mandatory": False,
    },
}

ESRS_STANDARDS = {
    "ESRS 1": "General Requirements",
    "ESRS 2": "General Disclosures",
    "E1": "Climate Change",
    "E2": "Pollution",
    "E3": "Water and Marine Resources",
    "E4": "Biodiversity and Ecosystems",
    "E5": "Resource Use and Circular Economy",
    "S1": "Own Workforce",
    "S2": "Workers in the Value Chain",
    "S3": "Affected Communities",
    "S4": "Consumers and End Users",
    "G1": "Business Conduct",
}


# ═══════════════════════════════════════════════════════════════════════════════
# EU Taxonomy
# ═══════════════════════════════════════════════════════════════════════════════

EU_TAXONOMY_OBJECTIVES = [
    "Climate change mitigation",
    "Climate change adaptation",
    "Sustainable use and protection of water and marine resources",
    "Transition to a circular economy",
    "Pollution prevention and control",
    "Protection and restoration of biodiversity and ecosystems",
]

EU_TAXONOMY_CRITERIA = {
    "substantial_contribution": "Activity makes a substantial contribution to at least one environmental objective",
    "do_no_significant_harm": "Activity does not significantly harm any other environmental objective",
    "minimum_safeguards": "Activity complies with minimum social safeguards (OECD Guidelines, UN Guiding Principles)",
    "technical_screening": "Activity meets technical screening criteria in Climate Delegated Act",
}

TAXONOMY_ACTIVITIES_CLIMATE = {
    "electricity_generation": {"threshold": "100 gCO2e/kWh lifecycle"},
    "construction": {"threshold": "Nearly zero-energy building standard"},
    "transport": {"threshold": "Zero tailpipe emissions (new vehicles by 2035)"},
    "manufacturing": {"threshold": "Top 10% best performers in sector"},
    "forestry": {"threshold": "Sustainable forest management practices"},
    "data_processing": {"threshold": "PUE ≤ 1.3 for data centres, ≥90% renewable"},
    "hydrogen": {"threshold": "Lifecycle emissions < 3 tCO2e/tH2"},
}


# ═══════════════════════════════════════════════════════════════════════════════
# Paris Agreement & Science-Based Targets
# ═══════════════════════════════════════════════════════════════════════════════

PARIS_AGREEMENT = {
    "temperature_target": "1.5°C above pre-industrial levels (with 2°C limit)",
    "peaking_year": "Global emissions to peak as soon as possible",
    "net_zero_year": "2050 (global net-zero CO2 emissions)",
    "annual_reduction_1_5c": "7.6% per year from 2020 to 2030 for 1.5°C",
    "annual_reduction_2c": "2.7% per year from 2020 to 2030 for 2°C",
    "global_carbon_budget_1_5c": "~400 GtCO2 from 2020 (for 50% chance of 1.5°C)",
    "global_carbon_budget_2c": "~1150 GtCO2 from 2020 (for 67% chance of 2°C)",
}

SBTI_TARGETS = {
    "near_term": {
        "description": "5-10 year emission reduction targets",
        "minimum_reduction": "42% by 2030 (from base year) for 1.5°C aligned",
        "coverage": "Scope 1+2 mandatory, Scope 3 if >40% of total",
        "base_year": "Most recent year with verified data",
    },
    "long_term": {
        "description": "Targets to reach net-zero by 2050",
        "minimum_reduction": "90% absolute reduction across all scopes",
        "residual_emissions": "≤10% of base year emissions neutralized",
    },
    "scope_3_threshold": {
        "description": "Scope 3 must be included if >40% of total",
        "coverage_requirement": "Cover at least 2/3 of Scope 3 emissions",
    },
}

# Carbon budget by sector (tCO2e per $1M revenue, 2025-2050)
CARBON_BUDGET_SECTOR = {
    "technology": 2500,
    "financial_services": 5000,
    "energy": 200000,
    "manufacturing": 20000,
    "transportation": 50000,
    "retail": 9000,
    "healthcare": 6000,
    "real_estate": 9000,
    "consumer_goods": 13500,
    "agriculture": 28000,
}


# ═══════════════════════════════════════════════════════════════════════════════
# TCFD — Task Force on Climate-related Financial Disclosures
# ═══════════════════════════════════════════════════════════════════════════════

TCFD_PILLARS = {
    "governance": {
        "description": "Board oversight and management role in climate risk",
        "recommendations": [
            "Board oversight of climate-related risks and opportunities",
            "Management's role in assessing and managing climate risks",
        ],
    },
    "strategy": {
        "description": "Climate risks, opportunities, and impact on business",
        "recommendations": [
            "Climate-related risks and opportunities identified",
            "Impact on business strategy and financial planning",
            "Resilience under different climate scenarios (2°C, 1.5°C)",
        ],
    },
    "risk_management": {
        "description": "Processes for identifying and managing climate risks",
        "recommendations": [
            "Processes for identifying climate risks",
            "Processes for managing climate risks",
            "Integration into overall risk management",
        ],
    },
    "metrics_targets": {
        "description": "Metrics and targets used to assess climate performance",
        "recommendations": [
            "Climate-related metrics used",
            "Scope 1, 2, 3 GHG emissions",
            "Targets and performance against targets",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
# Industry Benchmarks
# ═══════════════════════════════════════════════════════════════════════════════

INDUSTRY_BENCHMARKS = {
    "technology": {
        "scope_1_2_intensity": {"best": 20, "median": 50, "worst": 150, "unit": "tCO2e/$M"},
        "scope_3_intensity": {"best": 80, "median": 200, "worst": 500, "unit": "tCO2e/$M"},
        "renewable_energy": {"best": 100, "median": 60, "worst": 10, "unit": "%"},
        "sbti_coverage": {"best": 100, "median": 30, "worst": 0, "unit": "%"},
        "top_performers": ["Microsoft", "Apple", "Google", "Salesforce"],
    },
    "financial_services": {
        "scope_1_2_intensity": {"best": 5, "median": 15, "worst": 50, "unit": "tCO2e/$M"},
        "scope_3_intensity": {"best": 200, "median": 500, "worst": 2000, "unit": "tCO2e/$M"},
        "financed_emissions": {"best": 50, "median": 200, "worst": 1000, "unit": "tCO2e/$M"},
        "top_performers": ["BNP Paribas", "ING", "Standard Chartered"],
    },
    "energy": {
        "scope_1_2_intensity": {"best": 2000, "median": 5000, "worst": 15000, "unit": "tCO2e/$M"},
        "renewable_capacity": {"best": 50, "median": 15, "worst": 0, "unit": "%"},
        "methane_intensity": {"best": 0.1, "median": 0.5, "worst": 2.0, "unit": "%"},
        "top_performers": ["Ørsted", "NextEra Energy", "Iberdrola"],
    },
    "manufacturing": {
        "scope_1_2_intensity": {"best": 200, "median": 500, "worst": 2000, "unit": "tCO2e/$M"},
        "energy_intensity": {"best": 50, "median": 150, "worst": 500, "unit": "MWh/$M"},
        "waste_recycled": {"best": 95, "median": 60, "worst": 20, "unit": "%"},
        "top_performers": ["Schneider Electric", "Siemens", "Johnson Controls"],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
# Emission Factors
# ═══════════════════════════════════════════════════════════════════════════════

EMISSION_FACTORS = {
    "energy": {
        "natural_gas": {"factor": 0.185, "unit": "kgCO2e/kWh"},
        "coal": {"factor": 0.341, "unit": "kgCO2e/kWh"},
        "oil": {"factor": 0.254, "unit": "kgCO2e/kWh"},
        "grid_us": {"factor": 0.386, "unit": "kgCO2e/kWh"},
        "grid_eu": {"factor": 0.230, "unit": "kgCO2e/kWh"},
        "grid_china": {"factor": 0.555, "unit": "kgCO2e/kWh"},
        "grid_india": {"factor": 0.708, "unit": "kgCO2e/kWh"},
        "solar": {"factor": 0.041, "unit": "kgCO2e/kWh"},
        "wind": {"factor": 0.011, "unit": "kgCO2e/kWh"},
        "nuclear": {"factor": 0.012, "unit": "kgCO2e/kWh"},
        "hydro": {"factor": 0.024, "unit": "kgCO2e/kWh"},
    },
    "transport": {
        "car_gasoline": {"factor": 0.192, "unit": "kgCO2e/km"},
        "car_diesel": {"factor": 0.171, "unit": "kgCO2e/km"},
        "car_ev": {"factor": 0.053, "unit": "kgCO2e/km"},
        "bus": {"factor": 0.089, "unit": "kgCO2e/km"},
        "train": {"factor": 0.041, "unit": "kgCO2e/km"},
        "flight_short": {"factor": 0.255, "unit": "kgCO2e/km"},
        "flight_long": {"factor": 0.195, "unit": "kgCO2e/km"},
        "ship_container": {"factor": 0.016, "unit": "kgCO2e/tonne-km"},
    },
    "materials": {
        "steel": {"factor": 1.85, "unit": "tCO2e/tonne"},
        "aluminum": {"factor": 8.24, "unit": "tCO2e/tonne"},
        "cement": {"factor": 0.62, "unit": "tCO2e/tonne"},
        "plastic": {"factor": 1.89, "unit": "tCO2e/tonne"},
        "paper": {"factor": 0.70, "unit": "tCO2e/tonne"},
        "glass": {"factor": 0.86, "unit": "tCO2e/tonne"},
        "copper": {"factor": 3.80, "unit": "tCO2e/tonne"},
    },
}

# Global warming potentials (IPCC AR6)
GLOBAL_WARMING_POTENTIALS = {
    "CO2": 1,
    "CH4": {"100yr": 27.9, "20yr": 81.2},
    "N2O": {"100yr": 273, "20yr": 273},
    "HFC-134a": 1530,
    "SF6": 25200,
    "NF3": 17200,
    "PFC-14": 7390,
    "PFC-116": 11100,
}


# ═══════════════════════════════════════════════════════════════════════════════
# Framework Integration Helpers
# ═══════════════════════════════════════════════════════════════════════════════

SUPPORTED_FRAMEWORKS = [
    "CSRD",       # Corporate Sustainability Reporting Directive (EU)
    "EU Taxonomy", # EU Taxonomy Regulation
    "TCFD",       # Task Force on Climate-related Financial Disclosures
    "CDP",        # Carbon Disclosure Project
    "GRI",        # Global Reporting Initiative
    "SASB",       # Sustainability Accounting Standards Board
    "Paris Agreement",  # Paris Agreement targets
    "SBTi",       # Science Based Targets initiative
    "ESRS",       # European Sustainability Reporting Standards
    "SFDR",       # Sustainable Finance Disclosure Regulation
    "ISSB",       # International Sustainability Standards Board
]


def get_framework_requirements(framework: str) -> dict[str, Any]:
    """Get requirements for a specific framework."""
    frameworks = {
        "CSRD": {
            "name": "Corporate Sustainability Reporting Directive",
            "region": "EU",
            "mandatory": True,
            "effective_date": "2024 (large companies), 2026 (listed SMEs)",
            "key_requirements": ["Double materiality", "ESRS standards", "Third-party assurance", "Digital tagging"],
            "standards": list(ESRS_STANDARDS.keys()),
        },
        "EU Taxonomy": {
            "name": "EU Taxonomy Regulation",
            "region": "EU",
            "mandatory": True,
            "effective_date": "2022",
            "key_requirements": ["Substantial contribution", "DNSH", "Minimum safeguards", "Technical screening"],
            "objectives": EU_TAXONOMY_OBJECTIVES,
        },
        "TCFD": {
            "name": "Task Force on Climate-related Financial Disclosures",
            "region": "Global",
            "mandatory": False,
            "effective_date": "2017",
            "key_requirements": list(TCFD_PILLARS.keys()),
            "pillars": TCFD_PILLARS,
        },
        "CDP": {
            "name": "Carbon Disclosure Project",
            "region": "Global",
            "mandatory": False,
            "effective_date": "2000",
            "key_requirements": ["Climate change questionnaire", "Water security", "Forests"],
            "scoring": "A to D-",
        },
        "GRI": {
            "name": "Global Reporting Initiative",
            "region": "Global",
            "mandatory": False,
            "effective_date": "2000 (updated 2021)",
            "key_requirements": ["Universal standards", "Sector standards", "Topic standards"],
            "standards": ["GRI 1", "GRI 2", "GRI 3", "200 series", "300 series", "400 series"],
        },
        "SASB": {
            "name": "Sustainability Accounting Standards Board",
            "region": "Global (US focus)",
            "mandatory": False,
            "effective_date": "2018",
            "key_requirements": ["Industry-specific standards", "Financially material topics"],
            "industries": 77,
        },
        "SBTi": {
            "name": "Science Based Targets initiative",
            "region": "Global",
            "mandatory": False,
            "effective_date": "2015",
            "key_requirements": list(SBTI_TARGETS.keys()),
            "target_types": ["Near-term", "Long-term", "Net-zero"],
        },
    }
    
    return frameworks.get(framework, {"name": framework, "description": "Unknown framework"})
