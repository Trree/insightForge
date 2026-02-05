from typing import Dict

def validate_summary(summary: Dict) -> bool:
    """Validate LLM output structure."""
    required_fields = [
        "market_overview",
        "key_events",
        "sector_analysis",
        "investment_opportunities",
        "risks"
    ]

    for field in required_fields:
        if field not in summary:
            raise ValueError(f"Missing required field: {field}")

    if not isinstance(summary["key_events"], list):
        raise ValueError("key_events must be a list")

    if not isinstance(summary["sector_analysis"], dict):
        raise ValueError("sector_analysis must be a dict")

    if not isinstance(summary["investment_opportunities"], list):
        raise ValueError("investment_opportunities must be a list")

    if not isinstance(summary["risks"], list):
        raise ValueError("risks must be a list")

    return True
