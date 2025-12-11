import json

from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.answers.use_cases import GetAnswerUseCase
from application.answers.dto import GetDocumentDTO
from domain.document.model import Document
from infra.utils import ObjectMapper


class GetAnswerAdapter:

    __slots__ = ('_use_case', '_object_mapper')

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
            documents: list[Document] = await self._use_case.execute(prompt)
            presentation_documents: list[GetDocumentDTO] = []
            for document in documents:
                presentation_document: GetDocumentDTO = (
                    self._object_mapper.map_to_presentation(
                        document,
                        GetDocumentDTO,
                    )
                )
                presentation_documents.append(presentation_document)
                
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=presentation_documents, 
                status_code=200
            )
            return response

        except Exception as e:
            result: str = "Что то произошло не так при исполнении запроса"
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result, 
                status_code=500,
            )
            return response
