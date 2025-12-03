import time, uuid, os
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from .schemas import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    CompletionRequest,
    CompletionResponse,
)
from .agent import Agent
from .utils import auth_key, stream_generator

app = FastAPI(title="SkeedoAI – OpenAI compatible API", version="0.1.0")

# --------------------------------------------------------------
#   /v1/chat/completions
# --------------------------------------------------------------
@app.post("/v1/chat/completions")
async def chat_completion(
    payload: ChatCompletionRequest,
    authorized: bool = Depends(auth_key),
):
    # Build the prompt from the message list (system + user are already in the agent)
    user_msg = "\n".join([m.content for m in payload.messages if m.role == "user"])
    # Let the LangChain agent run
    try:
        result = await Agent.ainvoke({"input": user_msg})
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    answer = result["output"]
    response = ChatCompletionResponse(
        id=f"chatcmpl-{uuid.uuid4().hex}",
        object="chat.completion",
        created=int(time.time()),
        model=payload.model,
        choices=[
            Choice(
                index=0,
                message={"role": "assistant", "content": answer},
                finish_reason="stop",
            )
        ],
        usage={"prompt_tokens": len(user_msg), "completion_tokens": len(answer)},
    )

    if payload.stream:
        # Streaming response – each chunk is a tiny JSON line prefixed with `data: `
        async def event_stream():
            for chunk in stream_generator(answer):
                yield f"data: {json.dumps(chunk)}\n\n"
            yield "data: [DONE]\n\n"
        return StreamingResponse(event_stream(), media_type="text/event-stream")

    return JSONResponse(content=response.model_dump())

# --------------------------------------------------------------
#   /v1/completions  (legacy endpoint – just forwards to the agent)
# --------------------------------------------------------------
@app.post("/v1/completions")
async def completion(
    payload: CompletionRequest,
    authorized: bool = Depends(auth_key),
):
    # The simple completion endpoint treats the prompt as a single user message
    result = await Agent.ainvoke({"input": payload.prompt})
    answer = result["output"]
    response = CompletionResponse(
        id=f"cmpl-{uuid.uuid4().hex}",
        object="text_completion",
        created=int(time.time()),
        model=payload.model,
        choices=[{"text": answer, "index": 0, "finish_reason": "stop"}],
    )
    return JSONResponse(content=response.model_dump())
