from typing import Any, Dict, List

import chromadb

from .config import settings
from .embeddings import create_embeddings

chroma_client = chromadb.PersistentClient(path=settings.chroma_persist_dir)

EMBEDDING_BATCH_SIZE = 50


def get_collection():
    return chroma_client.get_or_create_collection(name=settings.chroma_collection_name)


def rebuild_collection(documents: List[Dict[str, Any]]) -> None:
    if not documents:
        return

    try:
        chroma_client.delete_collection(name=settings.chroma_collection_name)
    except Exception:
        pass

    collection = chroma_client.get_or_create_collection(name=settings.chroma_collection_name)

    ids = [str(document["id"]) for document in documents]
    texts = [document["content"] for document in documents]
    metadatas = [
        {"title": document["title"], "source": document["source"] or "unknown"}
        for document in documents
    ]

    for start in range(0, len(documents), EMBEDDING_BATCH_SIZE):
        end = start + EMBEDDING_BATCH_SIZE
        batch_texts = texts[start:end]
        batch_embeddings = create_embeddings(batch_texts)

        collection.add(
            ids=ids[start:end],
            documents=batch_texts,
            metadatas=metadatas[start:end],
            embeddings=batch_embeddings,
        )


def add_document(document: Dict[str, Any]) -> None:
    collection = get_collection()
    embedding = create_embeddings([document["content"]])[0]

    collection.add(
        ids=[str(document["id"])],
        documents=[document["content"]],
        metadatas=[{"title": document["title"], "source": document["source"] or "unknown"}],
        embeddings=[embedding],
    )


def count_vectors() -> int:
    return get_collection().count()


def get_vector_records(limit: int, offset: int) -> List[Dict[str, Any]]:
    collection = get_collection()
    result = collection.get(limit=limit, offset=offset, include=["documents", "metadatas"])

    records = []
    for idx, vector_id in enumerate(result["ids"]):
        records.append(
            {
                "id": vector_id,
                "document": result["documents"][idx],
                "metadata": result["metadatas"][idx],
            }
        )
    return records


def search(query: str, top_k: int):
    collection = get_collection()
    if not query.strip():
        return []

    query_embedding = create_embeddings([query])[0]
    result = collection.query(query_embeddings=[query_embedding], n_results=top_k)
    hits = []
    for idx, doc_id in enumerate(result["ids"][0]):
        if doc_id is None:
            continue
        hits.append(
            {
                "id": doc_id,
                "document": result["documents"][0][idx],
                "metadata": result["metadatas"][0][idx],
                "score": result["distances"][0][idx] if "distances" in result else None,
            }
        )
    return hits
