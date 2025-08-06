# services/embedding_service.py

def embed_text(text: str) -> list:
    # Stub: Replace with real embedding model or API call
    # For now, return a fake vector (e.g., hash of text)
    return [float(hash(text) % 1000) / 1000.0] * 10
