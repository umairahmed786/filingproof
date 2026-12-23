"""Everything that talks to Qdrant."""
import uuid

from qdrant_client import QdrantClient, models

from filingproof.config import COLLECTION, QDRANT_URL, VECTOR_SIZE

FILTER_FIELDS = ["ticker", "form", "period_end", "section"]


def connect():
    return QdrantClient(url=QDRANT_URL, timeout=60)


def create_collection(client, recreate=False):
    if recreate and client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    if client.collection_exists(COLLECTION):
        return
    client.create_collection(
        COLLECTION,
        vectors_config=models.VectorParams(size=VECTOR_SIZE, distance=models.Distance.COSINE),
    )
    for field in FILTER_FIELDS:  # makes filtering on these fields fast
        client.create_payload_index(COLLECTION, field, models.PayloadSchemaType.KEYWORD)


def point_id(chunk_id):
    """Same chunk_id -> same id, so loading twice replaces instead of duplicating."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, chunk_id))


def save_chunks(client, chunks, vectors):
    points = [models.PointStruct(id=point_id(c["chunk_id"]), vector=v, payload=c)
              for c, v in zip(chunks, vectors, strict=True)]
    client.upsert(COLLECTION, points=points, wait=True)


def search(client, vector, limit=5, **filters):
    """search(client, v, ticker="AAPL", section="mdna") -> list of (score, chunk)"""
    conditions = [models.FieldCondition(key=k, match=models.MatchValue(value=v))
                  for k, v in filters.items() if v is not None]
    result = client.query_points(
        COLLECTION, query=vector, limit=limit, with_payload=True,
        query_filter=models.Filter(must=conditions) if conditions else None,
    )
    return [(p.score, p.payload) for p in result.points]