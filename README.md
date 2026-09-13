# VyapaarAI (HawkWise) 🛒🚀
### Autonomous Street Vendor Digitalization & Micro-Credit Agent
**IBM SkillsBuild for University Engagements & AICTE Internship 2026**  
**Problem Statement No. 29: Street Vendor Digitalization Agent**  
**Primary Engine:** IBM Granite (`ibm/granite-3-8b-instruct`) on IBM watsonx.ai / IBM Cloud Lite

---

## 📌 Executive Summary
India's informal retail sector comprises over 10 million street vendors and hawkers. While UPI adoption is ubiquitous, vendors still face:
1. **Digital Invisibility:** Exclusion from Google Maps, OpenStreetMap, and Open Network for Digital Commerce (ONDC) buyer apps.
2. **Asymmetric Market Intelligence:** Vulnerability to volatile wholesale Mandi pricing without spoilage calculations.
3. **Scheme Underutilization:** Inability to claim collateral-free micro-credit loans under the **PM SVANidhi** scheme due to complex KYC paperwork.
4. **Vernacular & Literacy Barriers:** Inability to navigate English-heavy enterprise software.

**VyapaarAI** solves this by acting as an autonomous, voice-driven **Agentic Business Partner** powered by **IBM Granite Foundation Models** on **IBM watsonx.ai**.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                 VENDORS & HAWKERS (Vernacular Voice / Web UI)               │
│               Hindi / Marathi / Tamil / Telugu / Bengali / English          │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ Web Speech API / REST
┌──────────────────────────────────────▼──────────────────────────────────────┐
│                    VyapaarAI FastAPI Orchestrator Core                      │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │              IBM watsonx.ai Orchestrator (IBM Granite)              │   │
│   │                         Intent Router Node                          │   │
│   └──────┬──────────────┬──────────────┬───────────────┬────────────────┘   │
│          │              │              │               │                    │
│          ▼              ▼              ▼               ▼                    │
│   [Scheme RAG]   [Catalog & ONDC]  [Mandi Intel]  [QR & Marketing]          │
│   • PM SVANidhi   • Schema.org/    • APMC Mandi    • UPI QR Generator       │
│   • Street Vendor   Store JSON-LD    modal rates   • WhatsApp Broadcast     │
│     Act 2014      • Perishable     • Margin &        Creatives              │
│   • FSSAI Petty     Item flags       spoilage math • Printable Flyers       │
│     Vendor rules  • Voice-to-SKU   • Weather advice                         │
└──────────┬──────────────┴──────────────┴───────────────┴────────────────────┘
           │
           ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  Vector Knowledge Base (In-Memory / ChromaDB Embedding Cache)               │
│  • Official PM SVANidhi Gazette & Circulars                                 │
│  • Ministry of Housing and Urban Affairs (MoHUA) Guidelines                 │
│  • FSSAI Street Food Vendor Hygiene Code (Schedule 4)                       │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🌟 Key Features

- 🎙️ **Voice-First Vernacular Interface:** Speak naturally in colloquial Hindi, Marathi, Tamil, Telugu, or English.
- 🤖 **IBM Granite 3-8B Agentic Engine:** Multi-tool reasoning synthesizing hyper-local discovery, micro-credit schemes, and pricing roadmaps.
- 📈 **Real-Time Mandi Spot Rates & Spoilage Margin Advisor:** Real-time APMC wholesale price lookup with customizable waste/spoilage buffers (5-25%) and evening clearance pricing.
- 📜 **Zero-Hallucination PM SVANidhi RAG Navigator:** Step-by-step checklist for Tranche 1 (₹10,000), Tranche 2 (₹20,000), and Tranche 3 (₹50,000) collateral-free loans with 7% interest subsidy.
- 🌐 **ONDC & Schema.org Catalog Compiler:** Compiles voice-transcribed inventory into standardized JSON-LD micro-merchant catalogs.
- 💳 **Dynamic UPI QR & WhatsApp Marketing Studio:** Instant NPCI UPI QR code generation linked to PM SVANidhi ₹1,200/year cashback incentives and copy-paste vernacular broadcast flyers.

---

## ⚡ Quickstart Guide

### 1. Clone & Setup Environment
```bash
git clone https://github.com/your-username/ibm-aicte-vyapaarai.git
cd "c:\Users\Pranet\Downloads\IBM AICTE"
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure IBM watsonx.ai Credentials (Optional / Free Tier Ready)
Edit `.env` in the root folder:
```ini
IBM_WATSONX_APIKEY="your-ibm-cloud-api-key"
IBM_WATSONX_PROJECT_ID="your-watsonx-project-id"
IBM_WATSONX_URL="https://us-south.ml.cloud.ibm.com"
MODEL_ID="ibm/granite-3-8b-instruct"
```
*(Note: If no API key is supplied, VyapaarAI automatically runs in Grounded Local Runtime mode for offline demonstration and testing without breaking.)*

### 4. Run Application
```bash
# Windows Batch
run.bat

# Or Python direct
python start.py
```
Open your browser at: **`http://127.0.0.1:8000`**

---

## 🧪 Automated Testing

Run the full pytest suite:
```bash
pytest tests/ -v
```

---

## 📊 Evaluation & Compliance Framework

| Metric | Measurement Target | Validation Framework |
| :--- | :--- | :--- |
| **Faithfulness / Grounding** | `> 0.95` (Zero scheme fabrication) | RAG Grounding Verification |
| **Answer Relevance** | `> 0.90` to vendor context | Cosine Similarity / Granite Eval |
| **Token Execution Budget** | `< 800 tokens` per interaction | watsonx.ai Lite Token Meter |
| **Cloud Lite Compliance** | 100% Free-Tier Envelope | IBM Cloud Resource Meter |

---

## 📂 Project Structure
```
IBM AICTE/
├── backend/
│   ├── __init__.py
│   ├── config.py              # Config & IBM watsonx.ai settings
│   ├── ibm_granite_engine.py  # IBM Granite Foundation Model wrapper
│   ├── rag_knowledge_base.py  # Vector knowledge base for scheme circulars
│   ├── agent_router.py        # Multi-tool agentic orchestrator
│   ├── tools/
│   │   ├── mandi_tool.py      # APMC Mandi rates & spoilage math
│   │   ├── ondc_tool.py       # ONDC Schema.org JSON-LD compiler
│   │   ├── marketing_tool.py  # UPI QR code & WhatsApp flyer generator
│   │   └── scheme_tool.py     # PM SVANidhi eligibility evaluator
│   └── main.py                # FastAPI server & static router
├── data/
│   ├── pm_svanidhi_guidelines.txt
│   ├── street_vendors_act_2014.txt
│   ├── fssai_street_food_rules.txt
│   └── mandi_sample_data.json
├── static/
│   ├── index.html             # Responsive Single Page Application
│   ├── css/styles.css         # Custom styling
│   └── js/
│       ├── app.js             # Main frontend controller
│       └── voice.js           # Vernacular Web Speech STT/TTS
├── tests/
│   ├── test_agent.py
│   ├── test_tools.py
│   └── test_api.py
├── requirements.txt
├── .env.example
├── run.bat
├── start.py
├── PROJECT_REPORT.md          # Comprehensive AICTE Internship Report
└── PRESENTATION_SLIDES.md     # Viva / Jury Presentation Deck
```
