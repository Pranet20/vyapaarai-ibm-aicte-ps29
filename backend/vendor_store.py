import json
from pathlib import Path
from typing import Dict, Any, List, Optional
import uuid

VENDOR_DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "vendors.json"

DEFAULT_VENDORS = [
    {
        "id": "vendor_pune_ramesh",
        "name": "Ramesh Fruit Corner",
        "owner": "Ramesh Patil",
        "phone": "+91 98230 12345",
        "commodity": "Apple & Seasonal Fruits",
        "category": "Fresh Fruits",
        "location": "Camp Area, Pune, Maharashtra",
        "city": "Pune",
        "lat": 18.5167,
        "lng": 73.8795,
        "upi_id": "ramesh.fruits@upi",
        "rating": 4.8,
        "daily_target_revenue": 3500,
        "items": [
            {"id": "itm_1", "name": "Himachal Royal Apple", "price": 120, "unit": "Kg", "in_stock": True, "image": "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=400&q=80"},
            {"id": "itm_2", "name": "Fresh Yelakki Banana", "price": 40, "unit": "Dozen", "in_stock": True, "image": "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=400&q=80"},
            {"id": "itm_3", "name": "Nagpur Sweet Orange", "price": 80, "unit": "Kg", "in_stock": True, "image": "https://images.unsplash.com/photo-1582979512210-99b6a53386f9?auto=format&fit=crop&w=400&q=80"}
        ],
        "ledger": [
            {"date": "2026-09-12", "wholesale_cost": 2100, "sales_revenue": 3400, "spoilage_loss": 180, "net_profit": 1120}
        ]
    },
    {
        "id": "vendor_mumbai_suresh",
        "name": "Suresh Fresh Vegetables",
        "owner": "Suresh Sawant",
        "phone": "+91 98201 56789",
        "commodity": "Tomato & Greens",
        "category": "Fresh Vegetables",
        "location": "Dadar Flower & Veg Market, Mumbai",
        "city": "Mumbai",
        "lat": 19.0178,
        "lng": 72.8478,
        "upi_id": "suresh.veggies@upi",
        "rating": 4.9,
        "daily_target_revenue": 4200,
        "items": [
            {"id": "itm_4", "name": "Red Hybrid Tomatoes", "price": 32, "unit": "Kg", "in_stock": True, "image": "https://images.unsplash.com/photo-1592924357228-91a4daadcfea?auto=format&fit=crop&w=400&q=80"},
            {"id": "itm_5", "name": "Nashik Red Onions", "price": 38, "unit": "Kg", "in_stock": True, "image": "https://images.unsplash.com/photo-1508747703725-719777637510?auto=format&fit=crop&w=400&q=80"},
            {"id": "itm_6", "name": "Agra Potato", "price": 26, "unit": "Kg", "in_stock": False, "image": "https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=400&q=80"}
        ],
        "ledger": [
            {"date": "2026-09-12", "wholesale_cost": 2600, "sales_revenue": 4100, "spoilage_loss": 250, "net_profit": 1250}
        ]
    },
    {
        "id": "vendor_chennai_kavitha",
        "name": "Kavitha Flower & Banana Stall",
        "owner": "Kavitha Raman",
        "phone": "+91 94440 98765",
        "commodity": "Banana & Jasmine Flowers",
        "category": "Flowers & Produce",
        "location": "Koyambedu Wholesale Market, Chennai",
        "city": "Chennai",
        "lat": 13.0694,
        "lng": 80.1948,
        "upi_id": "kavitha.flowers@upi",
        "rating": 4.7,
        "daily_target_revenue": 3000,
        "items": [
            {"id": "itm_7", "name": "Madurai Jasmine Garland", "price": 50, "unit": "Strand", "in_stock": True, "image": "https://images.unsplash.com/photo-1599785209707-a456fc1337bb?auto=format&fit=crop&w=400&q=80"},
            {"id": "itm_8", "name": "Poovan Sweet Banana", "price": 35, "unit": "Dozen", "in_stock": True, "image": "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=400&q=80"}
        ],
        "ledger": [
            {"date": "2026-09-12", "wholesale_cost": 1500, "sales_revenue": 2800, "spoilage_loss": 120, "net_profit": 1180}
        ]
    },
    {
        "id": "vendor_delhi_amit",
        "name": "Amit Organic Fruit Stall",
        "owner": "Amit Kumar",
        "phone": "+91 98111 23456",
        "commodity": "Seasonal Fruits",
        "category": "Fresh Fruits",
        "location": "Azadpur Subzi Mandi, Delhi",
        "city": "Delhi",
        "lat": 28.7159,
        "lng": 77.1789,
        "upi_id": "amit.fruits@upi",
        "rating": 4.6,
        "daily_target_revenue": 5000,
        "items": [
            {"id": "itm_9", "name": "Kashmir Golden Apple", "price": 110, "unit": "Kg", "in_stock": True, "image": "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=400&q=80"},
            {"id": "itm_10", "name": "Fresh Papaya", "price": 45, "unit": "Kg", "in_stock": True, "image": "https://images.unsplash.com/photo-1517282009859-f000ec3b26fe?auto=format&fit=crop&w=400&q=80"}
        ],
        "ledger": [
            {"date": "2026-09-12", "wholesale_cost": 3000, "sales_revenue": 4900, "spoilage_loss": 300, "net_profit": 1600}
        ]
    }
]

class VendorStore:
    def __init__(self):
        self._load_vendors()

    def _load_vendors(self):
        if not VENDOR_DATA_FILE.exists():
            self._save_data(DEFAULT_VENDORS)
            self.vendors = DEFAULT_VENDORS
        else:
            try:
                with open(VENDOR_DATA_FILE, "r", encoding="utf-8") as f:
                    self.vendors = json.load(f)
            except Exception:
                self.vendors = DEFAULT_VENDORS

    def _save_data(self, data: List[Dict[str, Any]]):
        VENDOR_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(VENDOR_DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def get_all(self) -> List[Dict[str, Any]]:
        return self.vendors

    def get_by_id(self, vendor_id: str) -> Optional[Dict[str, Any]]:
        for v in self.vendors:
            if v["id"] == vendor_id:
                return v
        return self.vendors[0] if self.vendors else None

    def create(self, vendor_data: Dict[str, Any]) -> Dict[str, Any]:
        new_id = f"vendor_{uuid.uuid4().hex[:8]}"
        stall_name = vendor_data.get("name", "New Street Cart")
        new_vendor = {
            "id": new_id,
            "name": stall_name,
            "owner": vendor_data.get("owner", "Vendor Partner"),
            "phone": vendor_data.get("phone", "+91 98000 00000"),
            "commodity": vendor_data.get("commodity", "Fresh Produce"),
            "category": vendor_data.get("category", "General Hawkers"),
            "location": vendor_data.get("location", "Local Vending Zone"),
            "city": vendor_data.get("city", "Indian City"),
            "lat": float(vendor_data.get("lat", 18.5204)),
            "lng": float(vendor_data.get("lng", 73.8567)),
            "upi_id": vendor_data.get("upi_id") or f"{stall_name.lower().replace(' ', '')}@upi",
            "rating": 5.0,
            "daily_target_revenue": float(vendor_data.get("daily_target_revenue", 3000)),
            "items": [
                {
                    "id": f"itm_{uuid.uuid4().hex[:4]}",
                    "name": vendor_data.get("commodity", "Fresh Item"),
                    "price": 50,
                    "unit": "Kg",
                    "in_stock": True,
                    "image": "https://images.unsplash.com/photo-1610348725531-843dff563e2c?auto=format&fit=crop&w=400&q=80"
                }
            ],
            "ledger": []
        }
        self.vendors.insert(0, new_vendor)
        self._save_data(self.vendors)
        return new_vendor

    def add_product(self, vendor_id: str, product_data: Dict[str, Any]) -> Dict[str, Any]:
        vendor = self.get_by_id(vendor_id)
        if not vendor:
            raise ValueError("Vendor not found")
        
        new_item = {
            "id": f"itm_{uuid.uuid4().hex[:6]}",
            "name": product_data.get("name", "New Item"),
            "price": float(product_data.get("price", 50)),
            "unit": product_data.get("unit", "Kg"),
            "in_stock": bool(product_data.get("in_stock", True)),
            "image": product_data.get("image", "https://images.unsplash.com/photo-1610348725531-843dff563e2c?auto=format&fit=crop&w=400&q=80")
        }
        if "items" not in vendor:
            vendor["items"] = []
        vendor["items"].append(new_item)
        self._save_data(self.vendors)
        return new_item

    def toggle_stock(self, vendor_id: str, item_id: str) -> bool:
        vendor = self.get_by_id(vendor_id)
        if not vendor:
            return False
        for itm in vendor.get("items", []):
            if itm["id"] == item_id:
                itm["in_stock"] = not itm.get("in_stock", True)
                self._save_data(self.vendors)
                return itm["in_stock"]
        return False

    def delete_product(self, vendor_id: str, item_id: str) -> bool:
        vendor = self.get_by_id(vendor_id)
        if not vendor:
            return False
        vendor["items"] = [itm for itm in vendor.get("items", []) if itm["id"] != item_id]
        self._save_data(self.vendors)
        return True

    def record_sale(self, vendor_id: str, ledger_entry: Dict[str, Any]) -> Dict[str, Any]:
        vendor = self.get_by_id(vendor_id)
        if not vendor:
            raise ValueError("Vendor not found")
        
        cost = float(ledger_entry.get("wholesale_cost", 0))
        sales = float(ledger_entry.get("sales_revenue", 0))
        spoilage = float(ledger_entry.get("spoilage_loss", 0))
        net_profit = sales - cost - spoilage

        entry = {
            "date": ledger_entry.get("date", "Today"),
            "wholesale_cost": cost,
            "sales_revenue": sales,
            "spoilage_loss": spoilage,
            "net_profit": net_profit
        }
        if "ledger" not in vendor:
            vendor["ledger"] = []
        vendor["ledger"].insert(0, entry)
        self._save_data(self.vendors)
        return entry

vendor_store = VendorStore()
