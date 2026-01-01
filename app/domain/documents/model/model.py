from dataclasses import dataclass


@dataclass
class Document:
    """
    Сущность документа, используемая в доменной логике приложения.

    Атрибуты:
        id (int): Уникальный идентификатор документа.
        name (str): Читаемое имя документа, например, название файла.
        content (bytes): Содержимое документа в бинарном виде.
        content_type (str): MIME-тип содержимого документа, например,
            'application/pdf', 'text/plain', 'application/msword' и т.д.

    Применение:
        Класс используется для передачи и хранения информации о файле
        на уровне домена, без привязки к конкретной инфраструктуре
        хранения или API.
    """

    id: int
    name: str
    content: bytes
    content_type: str
