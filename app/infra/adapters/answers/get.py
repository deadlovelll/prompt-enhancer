from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.answers.dto import GetDocumentDTO
from application.answers.use_cases import GetAnswerUseCase
from domain.document_chunk.model import DocumentChunk
from domain.shared.exceptions import (
    DatabaseException, 
    UnexpectedException, 
    NoRelevantDataException,
)
from infra.utils import ObjectMapper


class GetAnswerAdapter:
    """
    Адаптер HTTP-слоя для получения ответа на текстовый запрос.

    Отвечает за:
    - вызов прикладного use case;
    - преобразование доменных моделей в DTO слоя представления;
    - формирование HTTP-ответа в формате JSON;
    - обработку доменных и непредвиденных ошибок.
    """

    __slots__ = ("_object_mapper", "_use_case")

    def __init__(
        self,
        use_case: GetAnswerUseCase,
        object_mapper: ObjectMapper,
    ) -> None:
        """
        Инициализирует адаптер получения ответа.

        Args:
            use_case (GetAnswerUseCase): Use case для получения
                релевантных документов по запросу.
            object_mapper (ObjectMapper): Маппер для преобразования
                доменных моделей в DTO.

        """
        self._use_case = use_case
        self._object_mapper = object_mapper

    async def get_answer(
        self,
        prompt: str,
    ) -> MsgSpecJSONResponse:
        """
        Обрабатывает текстовый запрос и возвращает HTTP-ответ.

        Выполняет:
        - получение релевантных документов через use case;
        - преобразование документов в DTO;
        - формирование JSON-ответа;
        - обработку ошибок приложения.

        Args:
            prompt (str): Текстовый запрос пользователя.

        Returns:
            MsgSpecJSONResponse: HTTP-ответ с результатами поиска
            или сообщением об ошибке.

        """
        try:
            # Получаем релевантные документы
            documents: list[DocumentChunk] = await self._use_case.execute(
                prompt,
            )
            # Создаем списко обьектов презентации
            presentation_documents: list[GetDocumentDTO] = []
            for document in documents:
                # Мапим доменный обьект в презентацию
                presentation_document: GetDocumentDTO = (
                    self._object_mapper.map_to_presentation(
                        document,
                        GetDocumentDTO,
                    )
                )
                # Добавляем обьект презентации в список
                presentation_documents.append(presentation_document)

            # Генерирум ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=presentation_documents,
                status_code=200,
            )
        
        # Отлавливаем ошибки базы данных
        except DatabaseException:
            # Формируем сообщение в случае доменной ошибки
            result: str = "Ошибка запроса, попробуйте позже"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=500,
            )
        
        # Отлавливаем ошибки, связанные с 
        # отсутствием релевантной информации
        except NoRelevantDataException:
            # Формируем сообщение в случае доменной ошибки
            result: str = "Не найдено релевантной информации"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=404,
            )

        # Отлавливаем неождианные ошибки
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
