import asyncio

from application.documents.services.vector_creator import VectorCreator
from application.documents.services.text_creator import TextCreator


class ChunkWriter:

    # Слоты для экономии памяти
    __slots__ = ("_vector_creator", "_text_creator")

    def __init__(
        self,
        vector_creator: VectorCreator,
        text_creator: TextCreator,
    ) -> None:

        # Модуль для загрузки данных в векторную базу
        self._vector_creator: VectorCreator = vector_creator
        # Модуль для загрузки данных в полнотекстовую базу
        self._text_creator: TextCreator = text_creator

    async def write(
        self,
        document_id: int,
        semantic_chunks: list[tuple[str, str]],
    ) -> None:

        async with asyncio.TaskGroup() as tg:
            tg.create_task(
                self._vector_creator.create(
                    document_id,
                    semantic_chunks,
                )
            )
            tg.create_task(
                self._text_creator.create(
                    document_id,
                    semantic_chunks,
                )
            )