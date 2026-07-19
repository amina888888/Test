from elasticsearch import AsyncElasticsearch
from src.config import settings
import logging

logger = logging.getLogger(__name__)
es_client = AsyncElasticsearch(settings.ELASTICSEARCH_URL)

async def init_es_index():
    index_name = "documents"
    exists = await es_client.indices.exists(index=index_name)
    if not exists:
        await es_client.indices.create(
            index=index_name,
            body={
                "mappings": {
                    "properties": {
                        "id": {"type": "integer"},
                        "text": {"type": "text", "analyzer": "russian"}
                    }
                }
            }
        )

async def index_document(doc_id: int, text: str):
    await es_client.index(index="documents", id=str(doc_id), body={"id": doc_id, "text": text})

async def deindex_document(doc_id: int):
    try:
        await es_client.delete(index="documents", id=str(doc_id))
    except Exception as e:
        logger.warning(f"Failed to delete {doc_id} from ES: {e}")

async def search_document_ids(query_text: str, limit: int = 100):
    try:
        response = await es_client.search(
            index="documents",
            body={
                "query": {"match": {"text": query_text}},
                "size": limit
            }
        )
        return [int(hit["_source"]["id"]) for hit in response["hits"]["hits"]]
    except Exception as e:
        logger.error(f"ES search error: {e}")
        return []
