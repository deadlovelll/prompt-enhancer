from fastapi import UploadFile

from domain.document.model import Document
from infra.utils.object_mapper import ObjectMapper


class FileMapper:
    
    __slots__ = ('_object_mapper')
    
    def __init__(
        self,
        object_mapper: ObjectMapper
    ) -> None:
        
        self._object_mapper: ObjectMapper = object_mapper
        
    async def map(
        self, 
        file: UploadFile,
        file_id: int,
    ) -> Document:
        
        upload_file: bytes = await file.read()
        raw_document: dict[str, int | str | bytes | None] = {
            "id": file_id,
            "name": file.filename,
            "content": upload_file,
            "content_type": file.content_type,
        }
        document: Document = self._object_mapper.map_from_raw(
            raw_document, 
            Document,
        )
        return document