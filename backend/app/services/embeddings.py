"""all-MiniLM-L6-v2 on ONNX Runtime: same vectors as sentence-transformers, without PyTorch."""
from functools import lru_cache

import httpx
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from app import config

_HUB = f"https://huggingface.co/{config.EMBEDDING_MODEL}/resolve/main"
_FILES = {"model.onnx": "onnx/model.onnx", "tokenizer.json": "tokenizer.json"}


def download_model() -> None:
    config.MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for local, remote in _FILES.items():
        target = config.MODEL_DIR / local
        if target.exists():
            continue
        part = target.with_suffix(".part")
        with httpx.stream("GET", f"{_HUB}/{remote}", follow_redirects=True, timeout=120) as r:
            r.raise_for_status()
            with open(part, "wb") as handle:
                for block in r.iter_bytes():
                    handle.write(block)
        part.rename(target)


class Embedder:
    def __init__(self):
        download_model()
        self.tokenizer = Tokenizer.from_file(str(config.MODEL_DIR / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=256)
        self.tokenizer.enable_padding()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.enable_cpu_mem_arena = False       # keeps memory low on small hosts
        self.session = ort.InferenceSession(str(config.MODEL_DIR / "model.onnx"), options,
                                            providers=["CPUExecutionProvider"])
        self.inputs = {i.name for i in self.session.get_inputs()}

    def encode(self, texts: list[str], batch_size: int = 16) -> np.ndarray:
        vectors = []
        for start in range(0, len(texts), batch_size):
            encoded = self.tokenizer.encode_batch(texts[start:start + batch_size])
            ids = np.array([e.ids for e in encoded], dtype=np.int64)
            mask = np.array([e.attention_mask for e in encoded], dtype=np.int64)
            feed = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
            hidden = self.session.run(None, {k: v for k, v in feed.items() if k in self.inputs})[0]
            if hidden.ndim == 3:                   # mean-pool token vectors
                weights = mask[..., None]
                hidden = (hidden * weights).sum(1) / weights.sum(1)
            vectors.append(hidden / np.linalg.norm(hidden, axis=1, keepdims=True))
        return np.vstack(vectors)


@lru_cache(maxsize=1)
def get_embedder() -> Embedder:
    return Embedder()
