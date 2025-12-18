import asyncio

from application.documents.services.vector_creator import VectorCreator


class ChunkWriter:
    
    # Слоты для экономии памяти
    __slots__ = ('_vector_creator')
    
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
        
        for chunk in semantic_chunks:
            async with asyncio.TaskGroup() as tg:
                tg.create_task(
                    self._process_chunk(
                        document_id,
                        chunk[0],
                        chunk[1],
                    )
                )
        
    async def _process_chunk(
        self, 
        document_id: int,
        chunk_id: str,
        chunk_content: str,
    ) -> None:
        
        async with asyncio.TaskGroup() as tg:
            tg.create_task(
                self._vector_creator.create(
                    document_id,
                    chunk_id,
                    chunk_content,
                )
            )