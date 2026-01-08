import unittest
from types import SimpleNamespace
from uuid import uuid4
import json
from unittest.mock import patch

from fastapi_msgspec.responses import MsgSpecJSONResponse

from core.constants.user import UserRole
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)
from infra.db.common.query import (
    CreateDocumentHistoryQuery,
    DeleteDocumentHistoryQuery,
    ListDocumentHistoryQuery,
    DocumentHistoryTupleCreator,
)
from infra.db.vector.client import VectorDbClient
from infra.utils import ObjectMapper
from infra.auth import UserAuthenticator
from infra.clients.auth import AuthClient
from infra.logger import Logger
from application.document_uploads.use_cases import ListDocumentUploadsUseCase
from infra.adapters.documents import ListDocumentsAdapter
from domain.shared.exceptions import (
    DatabaseException, 
    UnexpectedException, 
)


class TestListDocumentsAdapterIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self) -> None:
        self.client: VectorDbClient = VectorDbClient()
        await self.client.startup()
        self.object_mapper: ObjectMapper = ObjectMapper()
        self.repo: DocumentHistoryRepository = DocumentHistoryRepository(
            client=self.client,
            object_mapper=self.object_mapper,
            list_query=ListDocumentHistoryQuery(),
            create_query=CreateDocumentHistoryQuery(),
            delete_query=DeleteDocumentHistoryQuery(),
            tuple_creator=DocumentHistoryTupleCreator(),
            logger=Logger(),
        )
        self.use_case: ListDocumentUploadsUseCase = ListDocumentUploadsUseCase(
            self.repo,
        )
        self.auth_client: AuthClient = AuthClient()
        self.authenticator: UserAuthenticator = UserAuthenticator(
            auth_client=self.auth_client,
            object_mapper=self.object_mapper,
        )
        self.adapter: ListDocumentsAdapter = ListDocumentsAdapter(
            use_case=self.use_case,
            user_authenticator=self.authenticator,
            object_mapper=self.object_mapper,
        )

        self.admin: SimpleNamespace = SimpleNamespace(
            id=str(uuid4()),
            name="Admin",
            role=UserRole.ADMINISTRATOR,
        )
        self.user: SimpleNamespace = SimpleNamespace(
            id=str(uuid4()),
            name="User",
            role=UserRole.USER,
        )
        self.auth_token: str = "self-auth-token"

        await self.repo.create(self.admin, 100, "Admin Doc", 100)

    async def asyncTearDown(self) -> None:
        async with self.client.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute("DELETE FROM document_history;")
                await conn.commit()
        await self.client.shutdown()

    async def test_happy_path(self):
        response: MsgSpecJSONResponse = (
            await self.adapter.get_uploaded_documents(self.auth_token)
        )
        content: str = json.loads(response.body)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(len(content) > 0)
        self.assertEqual(content[0]["document_id"], 100)
        self.assertEqual(content[0]["created_by"], self.admin.id)

    async def test_user_role_raises_notpermitted(self):
        other_user_id: str = str(uuid4())
        with patch(
            (
                "infra.auth.user_authenticator.user_authenticator."
                "UserAuthenticator.authenticate"
            ),
            return_value=SimpleNamespace(
                id=other_user_id,
                name="Intruder",
                email="intruder@email.com",
                access_level=1,
                role=UserRole.USER,
            ),
        ):
            response: MsgSpecJSONResponse = (
                await self.adapter.get_uploaded_documents("token")
            )
            content: str = json.loads(response.body)

            self.assertEqual(response.status_code, 403)
            self.assertIn("У Вас нет прав", content)

    async def test_without_token_raises_notauthenticated(self):
        response: MsgSpecJSONResponse = (
            await self.adapter.get_uploaded_documents(None)
        )
        content: str = json.loads(response.body)
        self.assertEqual(response.status_code, 403)
        self.assertEqual("Пользователь не аутентифицирован", content)
        
    async def test_user_not_found_raises_notpermitted(self):
        with patch(
            (
                "infra.clients.auth.auth_client."
                "AuthClient.get"
            ),
            return_value=None,
        ):
            response: MsgSpecJSONResponse = (
                await self.adapter.get_uploaded_documents("token")
            )
            content: str = json.loads(response.body)
            self.assertEqual(response.status_code, 403)
            self.assertEqual("Пользователь не аутентифицирован", content)

    async def test_database_exception_is_handled(self):
        with patch(
            (
                "application.document_uploads.use_cases."
                "list.ListDocumentUploadsUseCase.execute"
            ),
            side_effect=DatabaseException,
        ):
            response: MsgSpecJSONResponse = (
                await self.adapter.get_uploaded_documents("token")
            )
            content: str = json.loads(response.body)
            self.assertEqual(response.status_code, 500)
            self.assertIn("Ошибка запроса", content)

    async def test_unexpected_exception_is_handled(self):
        with patch(
            (
                "application.document_uploads.use_cases."
                "list.ListDocumentUploadsUseCase.execute"
            ),
            side_effect=UnexpectedException,
        ):
            response: MsgSpecJSONResponse = (
                await self.adapter.get_uploaded_documents("token")
            )
            content: str = json.loads(response.body)
            self.assertEqual(response.status_code, 500)
            self.assertIn(
                "Что то произошло не так при исполнении запроса", 
                content,
            )