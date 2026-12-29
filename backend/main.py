from fastapi import FastAPI, HTTPException, Request
import base64
import os
import secrets
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from pathlib import Path
import logging
from backend.ibm_granite_engine import InferenceUnavailable

logger = logging.getLogger(__name__)

from backend.config import settings
from backend.agent_router import vyapaar_agent
from backend.rag_knowledge_base import rag_kb
from backend.tools.mandi_tool import mandi_tool
from backend.tools.ondc_tool import ondc_tool
from backend.tools.marketing_tool import marketing_tool
from backend.tools.scheme_tool import scheme_tool

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION
)


@app.middleware("http")
async def operator_access(request: Request, call_next):
    """Same-origin dashboard. Keep unauthenticated demos on loopback only."""
    origin = request.headers.get("origin")
    if request.method not in ("GET", "HEAD") and origin and origin != str(request.base_url).rstrip("/"):
        return JSONResponse({"detail": "Use the dashboard origin"}, status_code=403)
    password = os.getenv("VYAPAAR_OPERATOR_PASSWORD", "")
    if password:
        expected = b"Basic " + base64.b64encode(("operator:" + password).encode())
        if not secrets.compare_digest(request.headers.get("authorization", "").encode(), expected):
            return JSONResponse({"detail": "Operator sign-in required"}, status_code=401,
                                headers={"WWW-Authenticate": 'Basic realm="VyapaarAI", charset="UTF-8"'})
    else:
        local = {"127.0.0.1", "localhost", "::1", "testclient", "testserver"}
        if not request.client or request.client.host not in local or request.url.hostname not in local:
            return JSONResponse({"detail": "Configure private operator access"}, status_code=403)
    response = await call_next(request)
    if request.url.path.startswith(("/api/", "/static/generated_qr/")):
        response.headers["Cache-Control"] = "private, no-store"
    return response


from backend.translations import LANGUAGES
from backend.vendor_store import vendor_store, StorageError, RecordNotFound


@app.exception_handler(RecordNotFound)
async def missing_record(request: Request, exc: RecordNotFound):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(StorageError)
async def storage_failure(request: Request, exc: StorageError):
    logger.error("Vendor storage unavailable (%s)", type(exc.__cause__ or exc).__name__)
    return JSONResponse(status_code=503, content={"detail": "Vendor storage unavailable"})


# -------------------------------------------------------------
# Request / Response Schemas
# -------------------------------------------------------------
class VendorQueryRequest(BaseModel):
    query: str = Field(..., examples=["Camp area mein seasonal fruits bechta hoon, dukaan ko online kaise daalein?"])
    commodity: str = Field(default="Apple", examples=["Apple"])
    location: str = Field(default="Camp Area, Pune", examples=["Camp Area, Pune"])
    vendor_name: str = Field(default="Ramesh Fruit Corner", examples=["Ramesh Fruit Corner"])
    language: str = Field(default="en", examples=["en"])
    upi_id: Optional[str] = Field(default="ramesh.vendor@upi", examples=["ramesh.vendor@upi"])

class CreateVendorRequest(BaseModel):
    name: str
    owner: Optional[str] = "Street Vendor"
    phone: Optional[str] = "+91 98000 00000"
    commodity: str
    category: Optional[str] = "Fresh Produce"
    location: str
    city: Optional[str] = "Pune"
    lat: Optional[float] = 18.5167
    lng: Optional[float] = 73.8795
    upi_id: Optional[str] = None
    daily_target_revenue: Optional[float] = 3000

class AddProductRequest(BaseModel):
    name: str
    price: float
    unit: str = "Kg"
    in_stock: bool = True
    image: Optional[str] = None

class LedgerEntryRequest(BaseModel):
    date: str
    wholesale_cost: float = Field(ge=0, allow_inf_nan=False)
    sales_revenue: float = Field(ge=0, allow_inf_nan=False)
    spoilage_loss: float = Field(default=0.0, ge=0, allow_inf_nan=False)

class MandiQueryRequest(BaseModel):
    commodity: str
    location: Optional[str] = None

class ONDCGenerateRequest(BaseModel):
    vendor_name: str
    location_name: str
    category: str
    items: List[Dict[str, Any]]
    lat: Optional[float] = 18.5167
    lng: Optional[float] = 73.8795
    phone: Optional[str] = "+91-9876543210"

class UPIQRRequest(BaseModel):
    upi_id: str
    vendor_name: str
    amount: Optional[float] = None
    note: Optional[str] = "VyapaarAI Payment"

class SchemeEligibilityRequest(BaseModel):
    has_aadhaar: bool = True
    has_bank_account: bool = True
    has_tvc_card: bool = False
    vending_since_years: float = 2.0
    has_repaid_earlier_loans: bool = True

# -------------------------------------------------------------
# REST API Endpoints
# -------------------------------------------------------------
@app.get("/api/health")
def health_check():
    mode = vyapaar_agent.engine.mode
    count = len(vendor_store.get_all())
    return JSONResponse(status_code=503 if mode == "unavailable" else 200, content={
        "inference_mode": mode,
        "vendor_storage": "readable",
        "status": "DEGRADED" if mode == "unavailable" else "ONLINE",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "granite_model": settings.MODEL_ID,
        "ibm_watsonx_connected": mode == "cloud",
        "ibm_watsonx_url": settings.IBM_WATSONX_URL,
        "rag_document_chunks": len(rag_kb.documents),
        "supported_mandis": len(mandi_tool.get_all_markets()),
        "supported_languages": list(LANGUAGES.keys()),
        "total_active_vendors": count
    })

@app.get("/api/translations")
async def get_translations():
    return LANGUAGES

@app.get("/api/vendors")
def get_all_vendors():
    return vendor_store.get_all()

@app.get("/api/vendors/{vendor_id}")
def get_vendor(vendor_id: str):
    return vendor_store.get_by_id(vendor_id)

@app.post("/api/vendors")
def create_vendor(req: CreateVendorRequest):
    return vendor_store.create(req.model_dump())

@app.post("/api/vendors/{vendor_id}/products")
def add_vendor_product(vendor_id: str, req: AddProductRequest):
    try:
        return vendor_store.add_product(vendor_id, req.model_dump())
    except ValueError:
        raise HTTPException(422, "Invalid numeric value") from None

@app.post("/api/vendors/{vendor_id}/products/{item_id}/toggle")
def toggle_product_stock(vendor_id: str, item_id: str):
    success = vendor_store.toggle_stock(vendor_id, item_id)
    return {"success": True, "in_stock": success}

@app.delete("/api/vendors/{vendor_id}/products/{item_id}")
def delete_vendor_product(vendor_id: str, item_id: str):
    success = vendor_store.delete_product(vendor_id, item_id)
    return {"success": success}

@app.post("/api/vendors/{vendor_id}/ledger")
def record_vendor_sale(vendor_id: str, req: LedgerEntryRequest):
    try:
        return vendor_store.record_sale(vendor_id, req.model_dump())
    except ValueError:
        raise HTTPException(422, "Invalid numeric value") from None

@app.get("/api/zones")
async def get_vending_zones():
    """Returns statutory Town Vending Committee demarcated zones."""
    return [
        {"id": "zone_1", "name": "Camp Shivaji Market Vending Hub", "type": "VENDING_ZONE", "status": "APPROVED", "lat": 18.5167, "lng": 73.8795, "capacity": "120 Hawkers", "timing": "24x7 Open", "color": "#10b981"},
        {"id": "zone_2", "name": "FC Road Evening Bazaar", "type": "RESTRICTED_ZONE", "status": "TIMED_ACCESS", "lat": 18.5284, "lng": 73.8436, "capacity": "60 Hawkers", "timing": "5:00 PM - 10:00 PM", "color": "#f59e0b"},
        {"id": "zone_3", "name": "Pune Railway Station Exit Corridor", "type": "NO_VENDING_ZONE", "status": "PROHIBITED", "lat": 18.5289, "lng": 73.8744, "capacity": "0 Hawkers", "timing": "Clear Corridor", "color": "#ef4444"},
        {"id": "zone_4", "name": "Dadar Station Vegetable Market", "type": "VENDING_ZONE", "status": "APPROVED", "lat": 19.0178, "lng": 72.8478, "capacity": "250 Hawkers", "timing": "4:00 AM - 11:00 PM", "color": "#10b981"},
        {"id": "zone_5", "name": "Koyambedu Wholesale Periphery", "type": "VENDING_ZONE", "status": "APPROVED", "lat": 13.0694, "lng": 80.1948, "capacity": "300 Hawkers", "timing": "24x7 Open", "color": "#10b981"}
    ]

@app.post("/api/analyze")
def analyze_vendor_query(req: VendorQueryRequest):
    """
    Main Agentic Route: Analyzes vendor inquiry, calls tools, queries RAG,
    and runs IBM Granite LLM inference.
    """
    try:
        result = vyapaar_agent.process_vendor_request(
            query=req.query,
            commodity=req.commodity,
            location=req.location,
            vendor_name=req.vendor_name,
            language=req.language,
            upi_id=req.upi_id or "vendor@upi"
        )
        return JSONResponse(content=result)
    except InferenceUnavailable:
        raise HTTPException(503, "Cloud inference unavailable and simulation disabled") from None
    except Exception as exc:
        logger.error("Analysis failed (%s)", type(exc).__name__)
        raise HTTPException(500, "Analysis failed") from None

@app.get("/api/mandi/markets")
async def get_mandi_markets():
    return mandi_tool.get_all_markets()

@app.post("/api/mandi/rates")
async def get_mandi_rates(req: MandiQueryRequest):
    return mandi_tool.get_rates(commodity=req.commodity, location=req.location)

@app.get("/api/schemes")
async def get_scheme_summary(scheme: str = "pm_svanidhi"):
    return rag_kb.get_scheme_summary(scheme_key=scheme)

@app.post("/api/schemes/evaluate")
async def evaluate_scheme_eligibility(req: SchemeEligibilityRequest):
    return scheme_tool.evaluate_eligibility(
        has_aadhaar=req.has_aadhaar,
        has_bank_account=req.has_bank_account,
        has_tvc_card=req.has_tvc_card,
        vending_since_years=req.vending_since_years,
        has_repaid_earlier_loans=req.has_repaid_earlier_loans
    )

@app.post("/api/generate-ondc")
async def generate_ondc_catalog(req: ONDCGenerateRequest):
    return ondc_tool.generate_ondc_manifest(
        vendor_name=req.vendor_name,
        location_name=req.location_name,
        category=req.category,
        items=req.items,
        lat=req.lat or 18.5167,
        lng=req.lng or 73.8795,
        phone=req.phone
    )

@app.post("/api/generate-qr")
async def generate_upi_qr_code(req: UPIQRRequest):
    return marketing_tool.generate_upi_qr(
        upi_id=req.upi_id,
        vendor_name=req.vendor_name,
        amount=req.amount,
        note=req.note or "VyapaarAI Payment"
    )

# -------------------------------------------------------------
# Static Frontend Serving
# -------------------------------------------------------------
static_path = Path(__file__).resolve().parent.parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

@app.get("/")
async def serve_index():
    index_file = static_path / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "VyapaarAI API is running. Frontend static index.html not found."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
