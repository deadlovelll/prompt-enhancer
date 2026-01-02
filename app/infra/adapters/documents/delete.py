from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.documents.use_cases import DeleteDocumentUseCase
from domain.shared.exceptions import (
    DatabaseException,
    UnexpectedException,
)


class DeleteDocumentAdapter:

    # Слоты для экономии памяти
    __slots__ = ("_use_case")

    def __init__(
        self,
        use_case: DeleteDocumentUseCase,
    ) -> None:
        """
        Инициализирует адаптер удаления документа.

        Args:
            use_case (DeleteDocumentUseCase): Use case для удаления 
            документа в системе.

        """
        # Юзкейс для удаления документа в системе
        self._use_case: DeleteDocumentUseCase = use_case

    async def delete_document(
        self,
        document_id: int,
    ) -> MsgSpecJSONResponse:

        try:
            # Удаляем документ из баз данных
            await self._use_case.execute(document_id)
            # Формируем сообщение о успешном удалении
            result: str = "Документ успешно удален"
            # Генерирум ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=200,
            )

        # Отлавливаем ошибки, связанные с базой данных
        except DatabaseException:
            # Формируем сообщение в случае доменной ошибки
            result: str = "Ошибка запроса, попробуйте позже"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=500,
            )

        # Отлавливаем неожиданные ошибки
        except UnexpectedException:
            # Формируем сообщение в случае неожиданной ошибки
            result: str = "Что то произошло не так при исполнении запроса"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=500,
            )

        # Возвращаем ответ
        return response
