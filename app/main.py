# app/main.py
from __future__ import annotations

import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .settings import settings
from .model import embed_one, embed_many, embedding_dim, get_model

_START_TIME = int(time.time())

app = FastAPI(title="Embedding Service", version="0.1.0")


class EmbedRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1, max_length=256)


class EmbedResponse(BaseModel):
    model_id: str
    dim: int
    embeddings: list[list[float]]


class ModelObject(BaseModel):
    id: str
    object: str = "model"
    created: int
    owned_by: str = "local"


class ModelList(BaseModel):
    object: str = "list"
    data: list[ModelObject]


def _model_object() -> ModelObject:
    return ModelObject(id=settings.MODEL_ID, created=_START_TIME)


@app.get("/health")
def health():
    try:
        get_model()
        model_ready = True
    except Exception:
        model_ready = False
    return {"status": "ok" if model_ready else "degraded", "model_ready": model_ready}


@app.get("/v1/models", response_model=ModelList)
def list_models():
    return ModelList(data=[_model_object()])


@app.get("/v1/models/{model_id}", response_model=ModelObject)
def get_model_info(model_id: str):
    if model_id != settings.MODEL_ID:
        raise HTTPException(status_code=404, detail=f"Model '{model_id}' not found")
    return _model_object()


@app.get("/info")
def info():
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