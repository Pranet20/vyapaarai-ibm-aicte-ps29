import re
import math
from pathlib import Path
from typing import List, Dict, Any
from backend.config import settings

class RAGKnowledgeBase:
    """
    Retrieval-Augmented Generation (RAG) knowledge base for Street Vendor Regulations,
    PM SVANidhi Guidelines, FSSAI compliance, and Municipal Vending Laws.
    """
    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
        self.vocabulary: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}
        self.doc_vectors: List[Dict[str, float]] = []
        self._load_and_index_documents()

    def _tokenize(self, text: str) -> List[str]:
        return [w.lower() for w in re.findall(r'\b[a-zA-Z0-9_\-\u0900-\u097F]+\b', text)]

    def _load_and_index_documents(self):
        data_dir = settings.DATA_DIR
        files = [
            ("PM_SVANIDHI", data_dir / "pm_svanidhi_guidelines.txt"),
            ("STREET_VENDORS_ACT", data_dir / "street_vendors_act_2014.txt"),
            ("FSSAI_COMPLIANCE", data_dir / "fssai_street_food_rules.txt"),
        ]

        raw_chunks = []
        for doc_type, file_path in files:
            if not file_path.exists():
                continue
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Split into semantic sections
            sections = content.split("================================================================================")
            for sec in sections:
                sec_clean = sec.strip()
                if not sec_clean:
                    continue
                # Further split into subsections if large
                subsections = sec_clean.split("\n\n")
                curr_block = []
                for sub in subsections:
                    curr_block.append(sub.strip())
                    if len(" ".join(curr_block)) > 400:
                        chunk_text = "\n".join(curr_block)
                        raw_chunks.append({"source": doc_type, "text": chunk_text})
                        curr_block = []
                if curr_block:
                    chunk_text = "\n".join(curr_block)
                    raw_chunks.append({"source": doc_type, "text": chunk_text})

        self.documents = raw_chunks
        self._build_index()

    def _build_index(self):
        num_docs = len(self.documents)
        if num_docs == 0:
            return

        doc_freq = {}
        for doc in self.documents:
            tokens = set(self._tokenize(doc["text"]))
            for t in tokens:
                doc_freq[t] = doc_freq.get(t, 0) + 1

        self.idf = {t: math.log((num_docs + 1) / (df + 1)) + 1.0 for t, df in doc_freq.items()}

        self.doc_vectors = []
        for doc in self.documents:
            tokens = self._tokenize(doc["text"])
            vec = {}
            for t in tokens:
                vec[t] = vec.get(t, 0) + 1
            # TF-IDF calculation
            tfidf_vec = {t: count * self.idf.get(t, 1.0) for t, count in vec.items()}
            # Normalize vector
            norm = math.sqrt(sum(v * v for v in tfidf_vec.values())) or 1.0
            tfidf_vec = {t: v / norm for t, v in tfidf_vec.items()}
            self.doc_vectors.append(tfidf_vec)

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Retrieves the top-k most relevant grounded legal/scheme document chunks.
        """
        query_tokens = self._tokenize(query)
        if not query_tokens or not self.doc_vectors:
            return self.documents[:top_k]

        q_vec = {}
        for t in query_tokens:
            q_vec[t] = q_vec.get(t, 0) + 1
        q_tfidf = {t: count * self.idf.get(t, 1.0) for t, count in q_vec.items()}
        q_norm = math.sqrt(sum(v * v for v in q_tfidf.values())) or 1.0
        q_tfidf = {t: v / q_norm for t, v in q_tfidf.items()}

        scores = []
        for idx, d_vec in enumerate(self.doc_vectors):
            dot_product = sum(d_vec.get(t, 0.0) * score for t, score in q_tfidf.items())
            scores.append((dot_product, idx))

        scores.sort(reverse=True, key=lambda x: x[0])
        
        results = []
        for score, idx in scores[:top_k]:
            doc_data = self.documents[idx].copy()
            doc_data["relevance_score"] = round(float(score), 4)
            results.append(doc_data)
        return results

    def get_scheme_summary(self, scheme_key: str = "pm_svanidhi") -> Dict[str, Any]:
        """Returns structured metadata for common micro-vendor schemes."""
        if scheme_key.lower() in ("pm_svanidhi", "svanidhi", "loan"):
            return {
                "name": "PM SVANidhi (Prime Minister Street Vendor's AtmaNirbhar Nidhi)",
                "ministry": "Ministry of Housing and Urban Affairs (MoHUA)",
                "tranches": [
                    {"tranche": 1, "amount": "₹10,000", "tenure": "12 Months", "collateral": "Zero"},
                    {"tranche": 2, "amount": "₹20,000", "tenure": "18 Months", "collateral": "Zero"},
                    {"tranche": 3, "amount": "₹50,000", "tenure": "36 Months", "collateral": "Zero"}
                ],
                "subsidy": "7% Interest Subsidy per annum credited quarterly",
                "cashback": "Up to ₹1,200/year (₹100/month) for UPI transactions",
                "documents": [
                    "Aadhaar Card (linked with mobile)",
                    "Bank Passbook / IFSC Code",
                    "Certificate of Vending (CoV) / TVC Letter of Recommendation (LoR)"
                ],
                "portal_url": "https://pmsvanidhi.mohua.gov.in"
            }
        elif scheme_key.lower() in ("fssai", "food", "hygiene"):
            return {
                "name": "FSSAI Petty Food Business Registration (Form A)",
                "authority": "Food Safety and Standards Authority of India",
                "fee": "₹100 per annum",
                "eligibility": "Annual business turnover under ₹12 Lakhs",
                "hygiene_rules": [
                    "Clean potable water usage",
                    "Apron and head covering",
                    "Separated covered bins for wet and dry waste"
                ]
            }
        return {"error": "Scheme key not recognized"}

# Global singleton
rag_kb = RAGKnowledgeBase()
