import json
from random import randint
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.documents.services import ChunkDeleter
from application.documents.use_cases import DeleteDocumentUseCase
from core.constants.user import UserRole
from domain.user.model import User
from domain.document_chunks.model.model import DocumentChunk
from domain.shared.exceptions import DatabaseException, UnexpectedException
from infra.adapters.documents import DeleteDocumentAdapter
from infra.db.text.client.client import TextDbClient
from infra.db.text.query import (
    ActionCreator, 
    SearchQueryBuilder,
    TextDeleteQuery,
)
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.vector.client import VectorDbClient
from infra.db.vector.query import (
    CreateDocumentChunkQuery,
    DeleteQuery,
    ListDocumentsQuery,
    TupleCreator,
)
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)
from infra.db.common.query import (
    ListDocumentHistoryQuery,
    CreateDocumentHistoryQuery,
    DeleteDocumentHistoryQuery,
    DocumentHistoryTupleCreator,
)
from infra.logger import Logger
from infra.utils.object_mapper import ObjectMapper
from infra.auth import UserAuthenticator
from infra.clients.auth import AuthClient


class TestDeleteDocumentAdapterFunctional(unittest.IsolatedAsyncioTestCase):

    async def _get_response_content(
        self,
        response: MsgSpecJSONResponse,
    ) -> str:

        return json.loads(response.body.decode("utf-8"))

    async def asyncSetUp(self) -> None:
        self.vector_client: VectorDbClient = VectorDbClient()
        await self.vector_client.startup()

        self.text_client: TextDbClient = TextDbClient()
        await self.text_client.startup()
        self.index: str = "document_test"
        if not await self.text_client._client.indices.exists(
            index=self.index,
        ):
            await self.text_client._client.indices.create(index=self.index)

        self.logger: Logger = Logger()
        self.object_mapper: ObjectMapper = ObjectMapper()
        self.tuple_creator: TupleCreator = TupleCreator()
        self.create_query: CreateDocumentChunkQuery = (
            CreateDocumentChunkQuery()
        )
        self.doc_history_tuple_create: DocumentHistoryTupleCreator = (
            DocumentHistoryTupleCreator()
        )
        self.doc_history_delete_query: DeleteDocumentHistoryQuery = (
            DeleteDocumentHistoryQuery()
        )
        self.doc_history_list_query: ListDocumentHistoryQuery = (
            ListDocumentHistoryQuery()
        )
        self.doc_hsitory_create_query: CreateDocumentHistoryQuery = (
            CreateDocumentHistoryQuery()
        )
        self.doc_history_repo: DocumentHistoryRepository = (
            DocumentHistoryRepository(
                client=self.vector_client,
                object_mapper=self.object_mapper,
                list_query=self.doc_history_list_query,
                create_query=self.doc_hsitory_create_query,
                delete_query=self.doc_history_delete_query,
                tuple_creator=self.doc_history_tuple_create,
                logger=self.logger,
            )
        )
        self.text_delete_query = TextDeleteQuery()
        self.list_query: ListDocumentsQuery = ListDocumentsQuery()
        self.delete_query: DeleteQuery = DeleteQuery()

        self.vector_repo = VectorDocumentRepository(
            client=self.vector_client,
            object_mapper=self.object_mapper,
            list_query=self.list_query,
            create_query=self.create_query,
            delete_query=self.delete_query,
            tuple_creator=self.tuple_creator,
            logger=self.logger,
        )

        self.text_repo: TextDocumentRepository = TextDocumentRepository(
            client=self.text_client,
            search_query_builder=SearchQueryBuilder(),
            action_creator=ActionCreator(),
            delete_query=self.text_delete_query,
            logger=self.logger,
        )
        self.auth_client = AuthClient()
        self.user_auth = UserAuthenticator(
            object_mapper=self.object_mapper,
            auth_client=self.auth_client,
        )

        self.chunk_deleter: ChunkDeleter = ChunkDeleter(
            text_repo=self.text_repo,
            vector_repo=self.vector_repo,
            doc_history_repo=self.doc_history_repo,
        )
        self.delete_usecase: DeleteDocumentUseCase = DeleteDocumentUseCase(
            chunk_deleter=self.chunk_deleter,
        )
        self.adapter: DeleteDocumentAdapter = DeleteDocumentAdapter(
            use_case=self.delete_usecase,
            user_authenticator=self.user_auth,
        )
        self.user_id = str(uuid4())
        self.user: User = User(
            id=self.user_id,
            name="John Doe",
            email="admin@email.com",
            access_level=100,
            role=UserRole.ADMINISTRATOR,
        )
        self.auth_token = 'self-token-for-test'

    async def asyncTearDown(self) -> None:
        await self.vector_client.shutdown()
        await self.text_client._client.indices.delete(index=self.index)
        await self.text_client._client.close()

    async def test_delete_document_removes_from_both_databases_and_returns_response(
        self,
    ) -> None:

        chunk_id: str = str(uuid4())
        doc_id: int = randint(1000, 9999)
        vector_chunks: list[tuple[str, str]] = [(chunk_id, "vector chunk")]
        vectors: list[list[float]] = [[0.1] * 384]
        await self.vector_repo.create(
            self.user, 
            doc_id, 
            vector_chunks, 
            vectors,
            100,
        )

        text_chunks: list[tuple[str, str]] = [("1", "text chunk")]
        await self.text_repo.create(
            user=self.user,
            document_id=doc_id,
            semantic_chunks=text_chunks,
            index=self.index,
            access_level=100,
        )
        await self.text_client._client.indices.refresh(index=self.index)

        vector_results: list[DocumentChunk] = await self.vector_repo.get(
            self.user,
            [vectors[0]],
        )
        self.assertTrue(any(r.document_id == doc_id for r in vector_results))

        text_results: list[DocumentChunk] = await self.text_repo.get(
            self.user,
            "chunk",
            self.index,
        )
        self.assertTrue(any(r.document_id == doc_id for r in text_results))

        response: MsgSpecJSONResponse = await self.adapter.delete_document(
            self.auth_token,
            doc_id,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            await self._get_response_content(response),
            "Документ успешно удален",
        )

        vector_results_after: list[DocumentChunk] = await self.vector_repo.get(
            self.user,
            [vectors[0]],
        )
        self.assertFalse(
            any(r.document_id == doc_id for r in vector_results_after),
        )

        text_results_after: list[DocumentChunk] = await self.text_repo.get(
            self.user,
            "chunk",
            self.index,
        )
        self.assertFalse(
            any(r.document_id == doc_id for r in text_results_after),
        )
        
    async def test_delete_document_by_other_user_returns_403(self) -> None:
        owner_user_id: str = str(uuid4())
        owner_user: User = User(
            id=owner_user_id,
            name="Owner",
            email="owner@email.com",
            access_level=100,
            role=UserRole.MANAGER,
        )

        chunk_id: str = str(uuid4())
        doc_id: int = randint(1000, 9999)
        vector_chunks: list[tuple[str, str]] = [(chunk_id, "vector chunk")]
        vectors: list[list[float]] = [[0.1] * 384]

        await self.vector_repo.create(
            owner_user, 
            doc_id, 
            vector_chunks, 
            vectors, 
            100,
        )
        await self.text_repo.create(
            owner_user, 
            doc_id, 
            [("1", "text chunk")], 
            100,
        )
        await self.text_client._client.indices.refresh(index=self.index)

        other_user_token: str = "other-user-token"
        other_user_id: str = str(uuid4())
        with patch(
            (
                "infra.auth.user_authenticator.user_authenticator."
                "UserAuthenticator.authenticate"
            ),
            return_value=User(
                id=other_user_id,
                name="Intruder",
                email="intruder@email.com",
                access_level=100,
                role=UserRole.MANAGER,
            ),
        ):
            response: MsgSpecJSONResponse = await self.adapter.delete_document(
                other_user_token,
                doc_id,
            )

        self.assertEqual(response.status_code, 403)
        body: str = await self._get_response_content(response)
        self.assertEqual(
            body, 
            (
                "Документ не существует, или у вас нет "
                "прав на выполнение этого действия"
            )
        )

        vector_results_after: list[DocumentChunk] = await self.vector_repo.get(
            owner_user,
            [vectors[0]],
        )
        self.assertTrue(
            any(r.document_id == doc_id for r in vector_results_after)
        )

        text_results_after: list[DocumentChunk] = await self.text_repo.get(
            owner_user,
            "chunk",
            self.index,
        )
        self.assertTrue(
            any(r.document_id == doc_id for r in text_results_after)
        )
        
    async def test_returns_403_on_empty_token(self) -> None:
        doc_id: int = 1
        self.auth_token = None
        response: MsgSpecJSONResponse = await self.adapter.delete_document(
            self.auth_token,
            doc_id,
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            await self._get_response_content(response),
            "Пользователь не аутентифицирован",
        )

    async def test_delete_document_database_exception(self) -> None:
        with patch(
            "application.documents.use_cases.DeleteDocumentUseCase.execute",
            side_effect=DatabaseException("DB error"),
        ):
            response: MsgSpecJSONResponse = await self.adapter.delete_document(
                self.auth_token,
                1234,
            )
            self.assertEqual(response.status_code, 500)
            body = await self._get_response_content(response)
            self.assertEqual(body, "Ошибка запроса, попробуйте позже")

    async def test_delete_document_unexpected_exception(self) -> None:
        with patch(
            "application.documents.use_cases.DeleteDocumentUseCase.execute",
            side_effect=UnexpectedException("Boom"),
        ):
            response: MsgSpecJSONResponse = await self.adapter.delete_document(
                self.auth_token,
                1234,
            )
            self.assertEqual(response.status_code, 500)
            body = await self._get_response_content(response)
            self.assertEqual(
                body, 
                "Что то произошло не так при исполнении запроса",
            )
