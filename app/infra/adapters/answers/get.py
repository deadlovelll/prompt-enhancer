import json

from fastapi import Response

from application.answers.use_cases import GetAnswerUseCase


class GetAnswerAdapter:

    __slots__ = ('_use_case')

    def __init__(
        self,
        use_case: GetAnswerUseCase,
    ) -> None:

        self._use_case = use_case

    async def get_answer(
        self,
        prompt: str,
    ) -> Response:

        # try:
        result = await self._use_case.execute(prompt)
        result_json: str = json.dumps(result)
        response: Response = Response(content=result_json, status_code=200)
        return response

        # except Exception as e:
        #     print(e)
        #     result = "Что то произошло не так при исполнении запроса"
        #     response: Response = Response(content=result, status_code=500)
        #     return response
