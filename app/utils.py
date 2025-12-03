import time, uuid
from fastapi import Header, HTTPException

def auth_key(x_api_key: str = Header(None)):
    expected = os.getenv("SKEEDOAI_API_KEY")
    if expected and x_api_key != expected:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return True

def stream_generator(full_text: str):
    """Yield token chunks compatible with OpenAI's `data: {...}\\n\\n` format."""
    for i in range(0, len(full_text), 50):
        chunk = full_text[i:i+50]
        yield {
            "id": f"chatcmpl-{uuid.uuid4().hex}",
            "object": "chat.completion.chunk",
            "created": int(time.time()),
            "model": os.getenv("MODEL_ID", "skeedoai-gemma"),
            "choices": [{"delta": {"content": chunk}, "index": 0, "finish_reason": None}],
        }
        time.sleep(0.01)   # simulate token latency
