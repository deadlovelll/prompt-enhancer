from app.domain.document.model.model import Document
from infra.db.vector.client import VectorDbClient


class VectorDocumentRepository:

    __slots__ = ('_client')

    def __init__(
        self,
        client: VectorDbClient,
    ) -> None:

        self._client = client

    async def get(
        self, 
        vectors: list[list[float]],
    ) -> list[Document]:
        
        return []
