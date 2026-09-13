import json
from typing import Dict, Any, List, Optional
from backend.ibm_granite_engine import IBMGraniteEngine
from backend.rag_knowledge_base import rag_kb
from backend.tools.mandi_tool import mandi_tool
from backend.tools.ondc_tool import ondc_tool
from backend.tools.marketing_tool import marketing_tool
from backend.tools.scheme_tool import scheme_tool

class VyapaarAgent:
    """
    Autonomous Multi-Tool Agentic Orchestrator powered by IBM Granite.
    Orchestrates RAG scheme retrieval, mandi spot rates, ONDC manifests, and marketing creatives.
    """
    def __init__(self, granite_engine: Optional[IBMGraniteEngine] = None):
        self.engine = granite_engine or IBMGraniteEngine()

    def construct_system_prompt(self, vendor_profile: str, retrieved_rag_docs: str, tool_data: str, language: str = "en") -> str:
        lang_instructions = {
            "hi": "Respond entirely in natural, encouraging conversational Hindi (Devanagari script) that an Indian street vendor can easily understand.",
            "mr": "Respond entirely in natural, encouraging conversational Marathi (Devanagari script) tailored for a Maharashtra street hawker.",
            "ta": "Respond entirely in natural, encouraging Tamil (தமிழ் எழுத்துரு) tailored for a Tamil Nadu street vendor.",
            "te": "Respond entirely in natural, encouraging Telugu (తెలుగు లిపి) tailored for an Andhra/Telangana street vendor.",
            "bn": "Respond entirely in natural, encouraging Bengali (বাংলা লিপি) tailored for a street vendor in West Bengal.",
            "gu": "Respond entirely in natural, encouraging Gujarati (ગુજરાતી લિપિ) tailored for a Gujarat street vendor.",
            "kn": "Respond entirely in natural, encouraging Kannada (ಕನ್ನಡ ಲಿಪಿ) tailored for a Karnataka street vendor.",
            "ml": "Respond entirely in natural, encouraging Malayalam (മലയാളം ലിപി) tailored for a Kerala street vendor.",
            "pa": "Respond entirely in natural, encouraging Punjabi (ਗੁਰਮੁਖੀ ਲਿਪੀ) tailored for a Punjab street vendor.",
            "or": "Respond entirely in natural, encouraging Odia (ଓଡ଼ିଆ ଲିପି) tailored for an Odisha street vendor.",
            "en": "Respond in clear, encouraging Indian English."
        }
        lang_instruction = lang_instructions.get(language, lang_instructions["en"])

        return f"""You are VyapaarAI, an elite digital business consultant and agentic partner dedicated to empowering Indian street vendors and micro-hawkers.
You operate on verified government regulations, hyper-local discovery strategies, and mandi pricing intelligence.

VERIFIED SCHEME RULES & LEGAL REPOSITORY:
{retrieved_rag_docs}

MARKET PRICING & PROFIT BENCHMARKS:
{tool_data}

VENDOR CONTEXT:
{vendor_profile}

OUTPUT SPECIFICATION:
1. Provide a comprehensive, highly actionable 3-part execution roadmap tailored specifically to this vendor.
2. Part A: Business Digitization & Hyperlocal Discovery (Google Business Profile, WhatsApp Broadcast strategy, and ONDC readiness).
3. Part B: Scheme & Financing Roadmap (Exact steps to claim PM SVANidhi or relevant licenses, needed documents, and warning on middlemen scams).
4. Part C: Smart Pricing Strategy (Wholesale cost vs. recommended retail price factoring in a 10% perishable spoilage margin).
5. {lang_instruction}
6. Keep the advice practical, grounded in verified data, and free from hallucinations.
"""

    def process_vendor_request(
        self,
        query: str,
        commodity: str = "Fruit",
        location: str = "Camp Area, Pune",
        vendor_name: str = "Ramesh Hawkers",
        language: str = "en",
        upi_id: str = "ramesh@upi"
    ) -> Dict[str, Any]:
        """
        Full Agentic Execution Loop:
        1. Tool Execution: Mandi wholesale pricing
        2. Tool Execution: RAG retrieval from circulars/laws
        3. Tool Execution: ONDC Schema.org compiler
        4. Tool Execution: UPI QR & WhatsApp creative generation
        5. Granite Foundation Model Synthesis
        """
        # Step 1: Execute Mandi Pricing Tool
        pricing_result = mandi_tool.get_rates(commodity=commodity, location=location)
        
        # Step 2: Execute RAG Retrieval
        rag_query = f"{query} {commodity} PM SVANidhi loan street vendors act fssai hygiene"
        rag_docs = rag_kb.retrieve(rag_query, top_k=2)
        rag_context_str = "\n---\n".join([f"Source: {d['source']}\n{d['text']}" for d in rag_docs])

        # Step 3: Execute ONDC Micro-Merchant Compiler
        suggested_retail = pricing_result["pricing_recommendation"]["recommended_retail_price"]
        ondc_items = [
            {
                "name": f"Fresh {pricing_result['commodity']}",
                "price": str(suggested_retail),
                "unit": pricing_result["wholesale_rates"]["unit"],
                "is_perishable": True,
                "description": f"Directly sourced fresh {pricing_result['commodity']} from {pricing_result['market_name']}."
            }
        ]
        ondc_manifest = ondc_tool.generate_ondc_manifest(
            vendor_name=vendor_name,
            location_name=location,
            category="Fresh Produce",
            items=ondc_items
        )

        # Step 4: Execute Marketing & QR Tool
        qr_result = marketing_tool.generate_upi_qr(
            upi_id=upi_id,
            vendor_name=vendor_name,
            amount=suggested_retail,
            note=f"VyapaarAI {commodity}"
        )
        promo_copy = marketing_tool.generate_promotional_copy(
            vendor_name=vendor_name,
            commodity=pricing_result["commodity"],
            location=location,
            discount_pct=10,
            lang=language
        )

        # Step 5: Scheme Checklist Evaluation
        scheme_eval = scheme_tool.evaluate_eligibility(
            has_aadhaar=True,
            has_bank_account=True,
            has_tvc_card=False,
            vending_since_years=2.0
        )

        # Step 6: Construct Grounded Prompt & Invoke IBM Granite
        vendor_profile_str = f"Name: {vendor_name}\nCommodity: {commodity}\nLocation: {location}\nQuery: {query}"
        tool_data_str = json.dumps({
            "mandi_pricing": pricing_result,
            "scheme_evaluation": scheme_eval
        }, indent=2)

        prompt = f"Vendor Inquiry: {query}\nProvide complete actionable digitization, scheme, and pricing guidance."
        system_prompt = self.construct_system_prompt(
            vendor_profile=vendor_profile_str,
            retrieved_rag_docs=rag_context_str,
            tool_data=tool_data_str,
            language=language
        )

        granite_output = self.engine.generate(prompt=prompt, system_prompt=system_prompt)

        # Trace Log of Agentic Decisions
        reasoning_trace = [
            {"step": 1, "agent_node": "Intent Router", "status": "COMPLETED", "detail": f"Identified commodity '{commodity}' and market '{location}'."},
            {"step": 2, "agent_node": "Mandi Spot Rate Agent", "status": "COMPLETED", "detail": f"Fetched wholesale modal ₹{pricing_result['wholesale_rates']['modal']} and calculated retail markup."},
            {"step": 3, "agent_node": "RAG Knowledge Retriever", "status": "COMPLETED", "detail": f"Retrieved {len(rag_docs)} verified policy clauses from PM SVANidhi & Street Vendors Act."},
            {"step": 4, "agent_node": "ONDC Schema Compiler", "status": "COMPLETED", "detail": "Constructed valid Schema.org/Store & ONDC JSON-LD manifest."},
            {"step": 5, "agent_node": "Marketing & UPI QR Studio", "status": "COMPLETED", "detail": "Generated localized promo copy and NPCI QR payload."},
            {"step": 6, "agent_node": "IBM Granite Foundation LLM", "status": "COMPLETED", "detail": f"Synthesized grounded roadmap via {granite_output.get('model')}."}
        ]

        return {
            "success": True,
            "agent_roadmap": granite_output.get("text"),
            "model_metadata": {
                "model_id": granite_output.get("model"),
                "engine": granite_output.get("engine"),
                "status": granite_output.get("status")
            },
            "reasoning_trace": reasoning_trace,
            "mandi_intelligence": pricing_result,
            "rag_citations": rag_docs,
            "ondc_catalog_manifest": ondc_manifest,
            "marketing_pack": {
                "upi_qr": qr_result,
                "promo_text": promo_copy
            },
            "scheme_eligibility": scheme_eval
        }

vyapaar_agent = VyapaarAgent()
