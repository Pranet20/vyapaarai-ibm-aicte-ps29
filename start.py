import os
import sys
import uvicorn
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from backend.config import settings

def main():
    display_url = f"http://127.0.0.1:{settings.PORT}"
    print("=" * 70)
    print("🚀 STARTING VYAPAARAI: STREET VENDOR DIGITALIZATION AGENT")
    print("=" * 70)
    print(f"• Problem Statement: PS #29 (AICTE - 2026)")
    print(f"• Foundation Model:  {settings.MODEL_ID}")
    print(f"• Browser URL:       {display_url}")
    print(f"• RAG Data Path:     {settings.DATA_DIR}")
    print("=" * 70)
    print(f"\n👉 Open in your browser: {display_url}\n")

    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )

if __name__ == "__main__":
    main()
