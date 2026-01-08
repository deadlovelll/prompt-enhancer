from datetime import datetime

from dataclasses import dataclass


@dataclass
class DocumentUpload:
    id: int
    document_id: int
    document_name: str
    access_level: int
    created_at: datetime
    created_by: str
    created_by_name: str