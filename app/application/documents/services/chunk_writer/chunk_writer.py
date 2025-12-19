import asyncio

from application.documents.services.vector_creator import VectorCreator


class ChunkWriter:

    # Слоты для экономии памяти
    __slots__ = ("_vector_creator")

    def __init__(
        self,
        vector_creator: VectorCreator,
    ) -> None:

        # Модуль для загрузки данных в векторную базу
        self._vector_creator: VectorCreator = vector_creator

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