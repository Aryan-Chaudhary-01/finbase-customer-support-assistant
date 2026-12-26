"""Persistent ChromaDB index that rebuilds only when documents or chunk settings change."""
import hashlib
from functools import lru_cache

import chromadb
from chromadb.config import Settings

from app import config
from app.services.chunking import chunk_corpus
from app.services.embeddings import get_embedder

PIPELINE_VERSION = "1"


def corpus_fingerprint() -> str:
    digest = hashlib.sha256(
        f"{PIPELINE_VERSION}|{config.EMBEDDING_MODEL}|{config.CHUNK_SIZE}|{config.CHUNK_OVERLAP}".encode())
    for name in config.DOCUMENTS:
        digest.update((config.DATA_DIR / name).read_bytes())
    return digest.hexdigest()


@lru_cache(maxsize=1)
def _client():
    return chromadb.PersistentClient(path=config.VECTOR_DB_PATH,
                                     settings=Settings(anonymized_telemetry=False))


def build_index(force: bool = False):
    client, fingerprint = _client(), corpus_fingerprint()
    names = [c.name for c in client.list_collections()]
    if config.COLLECTION in names:
        collection = client.get_collection(config.COLLECTION, embedding_function=None)
        if not force and (collection.metadata or {}).get("fingerprint") == fingerprint:
            return collection
        client.delete_collection(config.COLLECTION)

    chunks = chunk_corpus()
    vectors = get_embedder().encode([c.embedding_text() for c in chunks])
    collection = client.create_collection(
        config.COLLECTION, embedding_function=None,
        metadata={"fingerprint": fingerprint}, configuration={"hnsw": {"space": "cosine"}})
    collection.add(ids=[c.id for c in chunks], embeddings=vectors.tolist(),
                   documents=[c.text for c in chunks], metadatas=[c.metadata() for c in chunks])
    return collection


if __name__ == "__main__":
    index = build_index(force=True)
    print(f"Indexed {index.count()} chunks into {config.VECTOR_DB_PATH}")
