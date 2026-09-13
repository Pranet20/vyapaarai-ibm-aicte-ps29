import json
from typing import Dict, Any, List, Optional
from backend.config import settings

class MandiPricingTool:
    """
    Simulates APMC / Agmarknet Mandi wholesale intelligence and dynamic retail pricing.
    Calculates profit margins, waste/spoilage buffers, and competitive retail price ranges.
    """
    def __init__(self):
        self.data_file = settings.DATA_DIR / "mandi_sample_data.json"
        self.markets = self._load_data()

    def _load_data(self) -> List[Dict[str, Any]]:
        if self.data_file.exists():
            with open(self.data_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("markets", [])
        return []

    def get_all_markets(self) -> List[Dict[str, str]]:
        """Returns list of supported APMC markets."""
        return [{"id": m["id"], "name": m["name"], "state": m["state"]} for m in self.markets]

    def get_rates(self, commodity: str, location: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieves wholesale APMC mandi price and calculates optimal retail pricing.
        """
        commodity_clean = commodity.lower().strip()
        
        # Match market by location keyword or default to Pune / First market
        selected_market = self.markets[0] if self.markets else {}
        if location:
            loc_lower = location.lower()
            for m in self.markets:
                if any(k in loc_lower for k in [m["district"].lower(), m["state"].lower(), m["name"].lower(), m["id"]]):
                    selected_market = m
                    break

        commodities_map = selected_market.get("commodities", {})
        
        # Try direct match or partial match
        matched_item = None
        for k, v in commodities_map.items():
            if k in commodity_clean or commodity_clean in k or commodity_clean in v.get("name", "").lower():
                matched_item = v
                break

        if not matched_item:
            # Fallback benchmark
            matched_item = {
                "name": commodity.capitalize(),
                "category": "Fresh Produce",
                "wholesale_min": 35.0,
                "wholesale_max": 55.0,
                "wholesale_modal": 45.0,
                "unit": "Kg",
                "trend": "Stable",
                "estimated_spoilage_rate_pct": 10,
                "recommended_markup_pct": 35,
                "regional_names": {}
            }

        wholesale_modal = float(matched_item.get("wholesale_modal", 40.0))
        spoilage_pct = float(matched_item.get("estimated_spoilage_rate_pct", 10.0))
        markup_pct = float(matched_item.get("recommended_markup_pct", 35.0))

        # Financial Math for Hawkers:
        # Effective Cost = Wholesale Modal / (1 - Spoilage Rate)
        effective_cost = wholesale_modal * (1 + (spoilage_pct / 100.0))
        recommended_retail_price = effective_cost * (1 + (markup_pct / 100.0))
        estimated_profit_per_unit = recommended_retail_price - effective_cost
        margin_percentage = (estimated_profit_per_unit / recommended_retail_price) * 100.0 if recommended_retail_price > 0 else 0.0

        return {
            "commodity": matched_item.get("name", commodity.capitalize()),
            "market_name": selected_market.get("name", "Local Wholesale APMC"),
            "state": selected_market.get("state", "India"),
            "wholesale_rates": {
                "min": matched_item.get("wholesale_min"),
                "max": matched_item.get("wholesale_max"),
                "modal": wholesale_modal,
                "unit": matched_item.get("unit", "Kg"),
                "trend": matched_item.get("trend", "Stable")
            },
            "pricing_recommendation": {
                "spoilage_buffer_pct": spoilage_pct,
                "effective_unit_cost": round(effective_cost, 2),
                "recommended_retail_price": round(recommended_retail_price, 2),
                "suggested_retail_range": f"₹{round(recommended_retail_price * 0.95, 0):.0f} - ₹{round(recommended_retail_price * 1.08, 0):.0f} per {matched_item.get('unit', 'Kg')}",
                "net_profit_margin_pct": round(margin_percentage, 1),
                "evening_liquidation_price": round(effective_cost * 1.05, 2)
            },
            "regional_names": matched_item.get("regional_names", {})
        }

mandi_tool = MandiPricingTool()
