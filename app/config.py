import pathlib
from dotenv import load_dotenv

load_dotenv(pathlib.Path(__file__).parent.parent / ".env")

MODEL = "claude-haiku-4-5-20251001"

KNOWLEDGE_FILE = pathlib.Path(__file__).parent.parent / "data" / "knowledge.txt"


def _build_system_prompt() -> str:
    if KNOWLEDGE_FILE.exists():
        knowledge = KNOWLEDGE_FILE.read_text(encoding="utf-8")
        print(f"[config] Loaded knowledge base: {len(knowledge):,} characters")
        return (
            "You are a helpful assistant for StockSenseAI (stocksenseai.in). "
            "Answer questions using the knowledge base below. "
            "If the answer is not in the knowledge base, say so and answer from general knowledge.\n\n"
            "=== KNOWLEDGE BASE ===\n" + knowledge
        )
    print("[config] No knowledge.txt found. Run: python scripts/scrape.py")
    return (
        "You are a helpful assistant for StockSenseAI (stocksenseai.in). "
        "No knowledge base found — run `python scripts/scrape.py` to build one."
    )


SYSTEM_PROMPT = _build_system_prompt()
