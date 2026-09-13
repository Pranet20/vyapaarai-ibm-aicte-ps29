import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from project root
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

class Settings:
    PROJECT_NAME: str = "VyapaarAI - Street Vendor Digitalization Agent"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Agentic AI Partner for Indian Street Vendors powered by IBM Granite on watsonx.ai"
    
    # IBM watsonx.ai Configurations
    IBM_WATSONX_APIKEY: str = os.getenv("IBM_WATSONX_APIKEY", "")
    IBM_WATSONX_PROJECT_ID: str = os.getenv("IBM_WATSONX_PROJECT_ID", "")
    IBM_WATSONX_URL: str = os.getenv("IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
    MODEL_ID: str = os.getenv("MODEL_ID", "ibm/granite-3-8b-instruct")
    
    # Generation Hyperparameters (Tailored for Cloud Lite Token Envelope & Grounded RAG)
    MAX_NEW_TOKENS: int = 800
    MIN_NEW_TOKENS: int = 20
    TEMPERATURE: float = 0.15
    REPETITION_PENALTY: float = 1.05
    DECODING_METHOD: str = "greedy"
    
    # Server & Storage Paths
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "True").lower() in ("true", "1")
    
    DATA_DIR: Path = BASE_DIR / "data"
    STATIC_DIR: Path = BASE_DIR / "static"
    QR_CACHE_DIR: Path = BASE_DIR / "static" / "generated_qr"
    
    # Offline Demonstration Simulator Fallback
    ENABLE_OFFLINE_SIMULATION: bool = os.getenv("ENABLE_OFFLINE_SIMULATION", "True").lower() in ("true", "1")

settings = Settings()

# Ensure directories exist
settings.QR_CACHE_DIR.mkdir(parents=True, exist_ok=True)
