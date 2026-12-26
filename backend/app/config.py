"""Central settings. Everything tunable lives here and can be set by environment variable."""
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")

DATA_DIR = BACKEND_DIR / "data"
MODEL_DIR = Path(os.getenv("MODEL_DIR", BACKEND_DIR / "models"))
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", str(BACKEND_DIR / "vector_store"))
FRONTEND_DIST = BACKEND_DIR.parent / "frontend" / "dist"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION = "finbase_kb"

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "700"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))
TOP_K = int(os.getenv("TOP_K", "5"))
RETRIEVAL_MODE = os.getenv("RETRIEVAL_MODE", "hybrid")  # hybrid | dense | bm25

# Abstention gate, tuned on app/evaluation/dev_questions.json (never on the test set).
MIN_SIMILARITY = float(os.getenv("MIN_SIMILARITY", "0.40"))
MIN_COVERAGE = float(os.getenv("MIN_COVERAGE", "0.65"))

LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.8-flash")
LLM_TIMEOUT = float(os.getenv("LLM_TIMEOUT", "30"))
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

DOCUMENTS = {
    "sample_1.pdf": ("fixed_deposits_wealth", "Fixed Deposits & Wealth"),
    "sample_2.pdf": ("payments_upi", "Payments, UPI & Refunds"),
    "sample_3.pdf": ("credit_cards", "Credit Cards"),
    "sample_4.pdf": ("savings_banking", "Savings Accounts"),
    "sample_5.pdf": ("personal_loans", "Personal Loans"),
    "sample_6.pdf": ("kyc_security", "KYC & Security"),
}
