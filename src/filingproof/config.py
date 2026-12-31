"""Every setting you may want to change, in one place."""
from pathlib import Path

MANIFEST = Path("data/manifest.csv")
PROCESSED = Path("data/processed")

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"  # reads at most 512 tokens
MAX_TOKENS = 400      # below 512, to leave room for a context line later
OVERLAP_TOKENS = 50

# Vector database
QDRANT_URL = "http://localhost:6333"
COLLECTION = "filings"
VECTOR_SIZE = 384     # fixed by the embedding model
BATCH_SIZE = 64       # chunks embedded at a time

# form -> (item number, words the title must contain, our section name)
SECTION_RULES = {
    "10-K": [
        ("1", "business", "business"),
        ("1A", "risk factors", "risk_factors"),
        ("1B", "unresolved staff", "staff_comments"),
        ("1C", "cybersecurity", "cybersecurity"),
        ("2", "properties", "properties"),
        ("3", "legal proceedings", "legal_proceedings"),
        ("4", "mine safety", "mine_safety"),
        ("5", "market for", "stock_and_buybacks"),
        ("6", "", "item_6"),  # title changed over the years, so accept any
        ("7", "discussion and analysis", "mdna"),
        ("7A", "market risk", "market_risk"),
        ("8", "financial statements", "financial_statements"),
        ("9", "disagreements", "accountant_changes"),
        ("9A", "controls and procedures", "controls"),
        ("9B", "other information", "other_information"),
        ("9C", "foreign jurisdictions", "foreign_inspections"),
        ("10", "directors", "directors"),
        ("11", "executive compensation", "executive_pay"),
        ("12", "security ownership", "ownership"),
        ("13", "relationships", "related_parties"),
        ("14", "principal account", "accountant_fees"),
        ("15", "exhibit", "exhibits"),
        ("16", "summary", "summary"),
    ],
    "10-Q": [
        ("1", "financial statements", "financial_statements"),
        ("2", "discussion and analysis", "mdna"),
        ("3", "market risk", "market_risk"),
        ("4", "controls and procedures", "controls"),
        ("1", "legal proceedings", "legal_proceedings"),
        ("1A", "risk factors", "risk_factors"),
        ("2", "unregistered sales", "stock_and_buybacks"),
        ("3", "defaults", "defaults"),
        ("4", "mine safety", "mine_safety"),
        ("5", "other information", "other_information"),
        ("6", "exhibits", "exhibits"),
    ],
}

# If one of these is missing, the script warns you
REQUIRED = {
    "10-K": ["business", "risk_factors", "mdna", "market_risk", "financial_statements"],
    "10-Q": ["financial_statements", "mdna", "market_risk", "risk_factors"],
}

# Words that tell us which company the question is about
COMPANY_NAMES = {
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "NVDA": "Nvidia",
    "AMZN": "Amazon",
    "TSLA": "Tesla",
}

COMPANY_WORDS = {
    "AAPL": ["apple", "aapl", "iphone", "ipad", "macbook", "imac", "airpod", "apple watch",
             "app store", "icloud", "siri"],
    "MSFT": ["microsoft", "msft", "azure", "xbox", "linkedin", "github", "microsoft 365"],
    "NVDA": ["nvidia", "nvda", "geforce", "cuda", "blackwell"],
    "AMZN": ["amazon", "amzn", "aws", "alexa", "kindle", "whole foods", "twitch"],
    "TSLA": ["tesla", "tsla", "cybertruck", "powerwall", "megapack", "model y", "supercharger"],
}


# Language model
LLM_URL = "https://api.groq.com/openai/v1/chat/completions"
LLM_MODEL = "openai/gpt-oss-120b"
LLM_KEY_NAME = "GROQ_API_KEY"  # name of the variable in .env
TOP_K = 5                         # chunks sent to the model