import pytest
from backend.agent_router import vyapaar_agent
from backend.rag_knowledge_base import rag_kb
from backend.ibm_granite_engine import IBMGraniteEngine

def test_rag_knowledge_retrieval():
    docs = rag_kb.retrieve("PM SVANidhi interest subsidy and collateral rules", top_k=2)
    assert len(docs) > 0
    assert any("SVANIDHI" in d.get("source", "") for d in docs)
    assert any("7%" in d.get("text", "") or "Tranche" in d.get("text", "") for d in docs)

def test_granite_engine_generation():
    engine = IBMGraniteEngine()
    res = engine.generate("Explain PM SVANidhi tranche benefits.")
    assert "text" in res
    assert len(res["text"]) > 20
    assert "Tranche" in res["text"] or "PM SVANidhi" in res["text"]

def test_full_agentic_workflow():
    output = vyapaar_agent.process_vendor_request(
        query="I sell fruits in Camp Pune. How to get loan and sell online?",
        commodity="Apple",
        location="Camp Area, Pune",
        vendor_name="Ramesh Fruits",
        language="en"
    )
    assert output["success"] is True
    assert "agent_roadmap" in output
    assert len(output["reasoning_trace"]) == 6
    assert "mandi_intelligence" in output
    assert "ondc_catalog_manifest" in output
    assert "marketing_pack" in output
