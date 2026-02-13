# app/main.py
from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .settings import settings
from .model import embed_one, embed_many, embedding_dim, get_model


app = FastAPI(title="Embedding Service", version="0.1.0")


class EmbedRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1, max_length=256)
    # 나중에 query/document 분리 필요하면 여기 확장


class EmbedResponse(BaseModel):
    model_id: str
    dim: int
    embeddings: list[list[float]]


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/info")
def info():
    # lazy load 한번 강제해서 부팅 시점 에러를 여기서 조기 확인(원하면 제거 가능)
    m = get_model()
    return {
        "model_id": settings.MODEL_ID,
        "device": settings.DEVICE,
        "dim": embedding_dim(),
        "normalize": settings.NORMALIZE,
        "backend": type(m).__name__,
    }


@app.post("/embed", response_model=EmbedResponse)
def embed(req: EmbedRequest):
    embs = embed_many(req.texts) if len(req.texts) > 1 else [embed_one(req.texts[0])]
    return EmbedResponse(model_id=settings.MODEL_ID, dim=embedding_dim(), embeddings=embs)