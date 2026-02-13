# app/model.py
from __future__ import annotations

from functools import lru_cache
from typing import List

import os
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer

from .settings import settings

def _model_local_dir() -> str:
    safe_name = settings.MODEL_ID.replace("/", "__")
    return str(Path(settings.MODELS_DIR) / safe_name)

@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    # 오프라인 강제
    if settings.OFFLINE_ONLY:
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"

    local_dir = _model_local_dir()
    if not os.path.isdir(local_dir):
        raise RuntimeError(
            f"Local model directory not found: {local_dir}\n"
            f"Run download_model.sh first."
        )

    # ✅ 온라인 repo_id가 아니라 로컬 경로로 로드
    model = SentenceTransformer(local_dir, device=settings.DEVICE)
    return model


def embedding_dim() -> int:
    model = get_model()
    # sentence-transformers 표준 API
    return int(model.get_sentence_embedding_dimension())


def embed_one(text: str) -> List[float]:
    model = get_model()
    vec = model.encode(
        text,
        normalize_embeddings=settings.NORMALIZE,
        convert_to_numpy=True,
        show_progress_bar=False,
    )
    return np.asarray(vec, dtype=np.float32).tolist()


def embed_many(texts: list[str]) -> list[list[float]]:
    model = get_model()
    mat = model.encode(
        texts,
        normalize_embeddings=settings.NORMALIZE,
        convert_to_numpy=True,
        show_progress_bar=False,
    )
    mat = np.asarray(mat, dtype=np.float32)
    return [row.tolist() for row in mat]