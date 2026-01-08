from datetime import datetime
import msgspec


class DocumentUploadDTO(msgspec.Struct):
    """
    DTO для передачи данных о загруженных документах через Msgspec.

    Атрибуты:
        id (int): Внутренний идентификатор записи.
        document_id (int): Идентификатор документа.
        document_name (str): Название документа.
        access_level (int): Уровень доступа документа
        created_at (datetime): Дата и время создания записи.
        created_by (str): Идентификатор пользователя, загрузившего 
        документ.
        created_by_name (str): Имя пользователя, загрузившего документ.
    """

    id: int
    document_id: int
    document_name: str
    access_level: int
    created_at: datetime
    created_by: str
    created_by_name: str