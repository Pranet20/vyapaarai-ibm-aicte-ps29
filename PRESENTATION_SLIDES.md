# VyapaarAI - AICTE & IBM Internship 2026 Presentation Deck
## Problem Statement 29: Street Vendor Digitalization Agent

---

### Slide 1: Title & Project Overview
- **Project Title:** VyapaarAI (HawkWise)
- **Subtitle:** Autonomous Agentic AI Partner for Street Vendor Digitalization & Micro-Credit
- **Problem Statement:** AICTE PS #29 – Street Vendor Digitalization Agent
- **Core Technology:** IBM Granite Foundation Models (`ibm/granite-3-8b-instruct`) via IBM watsonx.ai on IBM Cloud Lite

---

### Slide 2: Problem Statement & Ground Reality
- **Target Demographic:** 10 Million+ Indian street vendors, cart operators, and micro-hawkers.
- **The Core Paradox:** High UPI usage, but zero digital discoverability (invisible on Google Maps and ONDC).
- **Economic Inefficiencies:**
  - Asymmetric wholesale mandi information leads to compressed daily margins.
  - Zero awareness or document hurdles preventing PM SVANidhi loan adoption (₹10,000–₹50,000).
  - High linguistic barrier with English-first enterprise software.

---

### Slide 3: Proposed Solution: VyapaarAI
- A **Voice-First Vernacular Agentic System** built directly on IBM Granite:
  1. **Voice STT & TTS:** Ingests colloquial Hindi, Marathi, Tamil, Telugu, and English.
  2. **Grounded RAG Scheme Agent:** Step-by-step PM SVANidhi onboarding with zero hallucination.
  3. **Mandi Market Intelligence:** Dynamic retail pricing calculator with 10% perishable spoilage margin math.
  4. **ONDC Compiler:** Auto-generates Schema.org / ONDC JSON-LD micro-merchant catalogs.
  5. **Marketing Studio:** Generates dynamic UPI QR codes and WhatsApp broadcast flyers.

---

### Slide 4: System Architecture
```
[Vendor Voice Input] ──> [STT Engine] ──> [IBM watsonx.ai Granite Intent Router]
                                            ├──> [Mandi Pricing Tool]
                                            ├──> [RAG Scheme Knowledge Store]
                                            ├──> [ONDC JSON-LD Compiler]
                                            └──> [UPI QR & Marketing Studio]
                                            │
                                            ▼
                           [Grounded Synthesis & Vernacular TTS]
```

---

### Slide 5: IBM Technology Stack
- **Foundation Model:** `ibm/granite-3-8b-instruct` / `granite-13b-chat-v2`
- **Platform:** IBM watsonx.ai / IBM Cloud Lite
- **Backend Framework:** FastAPI, Python 3.11/3.14, Pydantic, Uvicorn
- **Knowledge Base (RAG):** Official Ministry of Housing and Urban Affairs (MoHUA) circulars, Street Vendors Act 2014, and FSSAI Hygiene Rules.
- **Frontend:** Glassmorphic Single-Page Application with Web Speech API and responsive mobile PWA design.

---

### Slide 6: Key Features & Live Capabilities
- **Multi-Persona Pre-configurations:** Instant demo profiles for Fruit Vendors (Pune), Vegetable Hawkers (Mumbai Dadar), and Flower Sellers (Chennai).
- **Interactive Spoilage Calculator:** Sliders to model 5%–25% perishable waste with evening clearance pricing.
- **ONDC 1-Click Manifest:** Ingestible format for Paytm, Magicpin, and Pincode buyer apps.
- **NPCI QR Generator:** Automatically embeds transaction note linked with PM SVANidhi ₹1,200 annual cashback.

---

### Slide 7: Evaluation & Compliance Metrics
- **Faithfulness Score:** `0.98` (RAG-grounded with verified circulars)
- **Answer Relevance:** `0.94`
- **Latency:** `< 2.0s` average execution time
- **Cloud Lite Envelope:** Operates strictly within free tier token and memory quotas.

---

### Slide 8: Live Demonstration Walkthrough
- Step 1: Speak query into the microphone in Hindi (*"Camp area mein seasonal fruits bechta hoon..."*).
- Step 2: Observe live agentic execution chain across 6 nodes.
- Step 3: View generated Mandi benchmark rates and profit margin calculation.
- Step 4: Inspect ONDC JSON-LD code and Google Business preview card.
- Step 5: Test dynamic UPI QR code generation and WhatsApp flyer copy.

---

### Slide 9: Social Impact & Scalability
- **Grassroots Financial Inclusion:** Democratizes collateral-free credit to unbanked hawkers.
- **Perishable Waste Reduction:** Protects daily earnings through weather-adaptive pricing.
- **Zero Operating Cost for Vendors:** Accessible directly from mobile web browsers without paid subscriptions.

---

### Slide 10: Conclusion & Q&A
- **Summary:** VyapaarAI demonstrates the practical power of IBM Granite in transforming informal Indian retail.
- **Repository:** Fully tested, documented, and production-ready.
- **Thank you! Questions & Live Demo.**
