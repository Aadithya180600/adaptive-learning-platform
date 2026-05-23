"""Vector DB operations for Qdrant."""

class QdrantClient:
    def __init__(self, host=None, api_key=None):
        self.host = host
        self.api_key = api_key

    def upsert_vectors(self, collection_name, vectors):
        raise NotImplementedError("QdrantClient.upsert_vectors must be implemented")

    def search_vectors(self, collection_name, query_vector, top_k=10):
        raise NotImplementedError("QdrantClient.search_vectors must be implemented")
