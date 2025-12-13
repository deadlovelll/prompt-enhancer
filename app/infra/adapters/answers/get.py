from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.answers.dto import GetDocumentDTO
from application.answers.use_cases import GetAnswerUseCase
from domain.document.model import DocumentChunk
from domain.shared.exceptions import DatabaseException
from infra.utils import ObjectMapper


class GetAnswerAdapter:

    __slots__ = ('_object_mapper', '_use_case')

    def __init__(
        self,
        use_case: GetAnswerUseCase,
        object_mapper: ObjectMapper,
    ) -> None:

        self._use_case = use_case
        self._object_mapper = object_mapper

    async def get_answer(
        self,
        prompt: str,
    ) -> MsgSpecJSONResponse:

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
            
        except (
            DatabaseException,
        ) as e:
            # Формируем сообщение в случае доменной ошибки
            result: str = "Ошибка запроса, попробуйте позже"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=500,
            )

        except Exception:
            # Формируем сообщение в случае неожиданной ошибки
            result: str = "Что то произошло не так при исполнении запроса"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=500,
            )

        # Возвращаем ответ
        return response
