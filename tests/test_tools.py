import pytest
from backend.tools.mandi_tool import mandi_tool
from backend.tools.ondc_tool import ondc_tool
from backend.tools.marketing_tool import marketing_tool
from backend.tools.scheme_tool import scheme_tool

def test_mandi_pricing_tool():
    res = mandi_tool.get_rates(commodity="apple", location="Pune")
    assert res is not None
    assert "wholesale_rates" in res
    assert res["wholesale_rates"]["modal"] > 0
    assert "pricing_recommendation" in res
    assert res["pricing_recommendation"]["recommended_retail_price"] > res["wholesale_rates"]["modal"]

def test_ondc_catalog_compiler():
    items = [{"name": "Fresh Apple", "price": "120.00", "unit": "Kg", "is_perishable": True}]
    manifest = ondc_tool.generate_ondc_manifest(
        vendor_name="Ramesh Fruits",
        location_name="Camp Area, Pune",
        category="Fresh Fruits",
        items=items
    )
    assert manifest["@context"] == "https://schema.org"
    assert manifest["@type"] == "LocalBusiness"
    assert len(manifest["hasOfferCatalog"]["itemListElement"]) == 1
    assert manifest["ondcProtocolCompliance"]["domain"] == "ONDC:RET10"

def test_marketing_tool_upi_qr():
    qr = marketing_tool.generate_upi_qr(
        upi_id="vendor@upi",
        vendor_name="Ramesh Fruit Corner",
        amount=120.0
    )
    assert qr["qr_base64"].startswith("data:image/png;base64,")
    assert "vendor@upi" in qr["upi_uri"]
    assert "120.00" in qr["upi_uri"]

def test_scheme_eligibility():
    eval_res = scheme_tool.evaluate_eligibility(
        has_aadhaar=True,
        has_bank_account=True,
        has_tvc_card=True,
        vending_since_years=2.5,
        has_repaid_earlier_loans=True
    )
    assert eval_res["eligible"] is True
    assert eval_res["recommended_tranche"] == "Tranche 3"
