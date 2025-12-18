from fastapi import UploadFile
from msgspec import Struct


class CreateDocumentDTO(Struct):
    file_id: int
    file: UploadFile
