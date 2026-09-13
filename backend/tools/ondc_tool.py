from typing import Dict, Any, List, Optional
import uuid

class ONDCCatalogCompiler:
    """
    Compiles unstructured street vendor voice/text inputs into standard
    ONDC (Open Network for Digital Commerce) JSON-LD retail schemas and Schema.org Store manifests.
    """
    
    @staticmethod
    def generate_ondc_manifest(
        vendor_name: str,
        location_name: str,
        category: str,
        items: List[Dict[str, Any]],
        lat: float = 18.5167,
        lng: float = 73.8795,
        phone: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Creates compliant Schema.org and ONDC JSON-LD manifest for micro-merchants.
        """
        store_id = f"ondc-store-{uuid.uuid4().hex[:8]}"
        
        offer_items = []
        for idx, item in enumerate(items):
            item_id = f"sku-{idx+1:03d}"
            name = item.get("name", "Fresh Item")
            price = str(item.get("price", "50.00"))
            unit = item.get("unit", "KGM")
            perishable = item.get("is_perishable", True)
            
            offer_items.append({
                "@type": "Offer",
                "@id": f"offer-{item_id}",
                "itemOffered": {
                    "@type": "Product",
                    "@id": f"product-{item_id}",
                    "name": name,
                    "description": item.get("description", f"Freshly sourced {name} from local wholesale mandi."),
                    "category": category or "Fresh Fruits & Vegetables",
                    "additionalProperty": [
                        {"name": "perishable", "value": "true" if perishable else "false"},
                        {"name": "origin", "value": "Local APMC Mandi"}
                    ]
                },
                "price": price,
                "priceCurrency": "INR",
                "unitCode": "KGM" if unit.lower() in ("kg", "kgm") else ("DZN" if "doz" in unit.lower() else "EA"),
                "availability": "https://schema.org/InStock"
            })

        manifest = {
            "@context": "https://schema.org",
            "@type": "LocalBusiness",
            "@id": store_id,
            "name": vendor_name or "Ramesh Micro-Vendor Corner",
            "image": "https://images.unsplash.com/photo-1610348725531-843dff563e2c?auto=format&fit=crop&w=600&q=80",
            "telephone": phone or "+91-9876543210",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": location_name or "Camp Area, Main Market",
                "addressLocality": "Pune",
                "addressRegion": "Maharashtra",
                "postalCode": "411001",
                "addressCountry": "IN"
            },
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": str(lat),
                "longitude": str(lng)
            },
            "paymentAccepted": ["Cash", "UPI"],
            "currenciesAccepted": "INR",
            "openingHours": "Mo-Su 07:00-21:00",
            "hasOfferCatalog": {
                "@type": "OfferCatalog",
                "name": "Daily Fresh Inventory",
                "itemListElement": offer_items
            },
            "ondcProtocolCompliance": {
                "version": "1.2.0",
                "domain": "ONDC:RET10", # Grocery / Food & Beverage
                "bap_id": "buyer-app.ondc.org",
                "bpp_id": f"vyapaarai.{store_id}.in"
            }
        }
        return manifest

ondc_tool = ONDCCatalogCompiler()
