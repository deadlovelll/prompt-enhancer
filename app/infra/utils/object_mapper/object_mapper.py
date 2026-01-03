from dataclasses import asdict
from enum import Enum
from typing import TypeVar

from dacite import Config, from_dict
from msgspec.structs import Struct
from msgspec.structs import asdict as msgsp_asdict

T = TypeVar("T")
TT = TypeVar("TT", bound=Struct)


class ObjectMapper:
    """
    Универсальный маппер между:
    - обычными dataclass-доменными объектами,
    - msgspec.Struct-презентационными объектами.

    Поддерживает три направления:
    1. map_from_raw: dict → domain dataclass
    2. map_to_presentation: domain dataclass → presentation Struct 
    (с фильтрацией полей)
    3. map_to_domain: presentation Struct → domain dataclass
    """

    def map_from_raw(self, data: dict, obj_class: type[T]) -> T:
        """
        Преобразует raw-dict в доменный объект при помощи 
        dacite.from_dict.

        :param data: входной словарь
        :param obj_class: класс доменной модели (обычно dataclass)
        :return: экземпляр доменной модели
        """
        # Конфиг для dacite: кастим все поля Enum
        config = Config(cast=[Enum])
        # Мапим словарь в домен
        domain_object = from_dict(obj_class, data, config=config)
        # Возвращаем результат
        return domain_object

    def map_to_presentation(self, domain_obj: T, obj_class: type[TT]) -> TT:
        """
        Преобразует доменный dataclass в msgspec.Struct.

        Делает:
        1. asdict(domain_obj) — превращаем dataclass в dict
        2. фильтрация полей по аннотациям Struct 
        (ненужные поля отбрасываются)
        3. инициализация Struct(**filtered_dict)

        :param domain_obj: доменный объект
        :param obj_class: целевой Struct-класс
        :return: Struct-презентационная модель
        """
        # Мапим домен в словарь
        obj_raw: dict = asdict(domain_obj)
        # Собираем поля структуры
        allowed_keys = obj_class.__annotations__.keys()
        # msgspec не принимает лишние поля - отсекаем их
        filtered_dict = {
            k: v for k, v in obj_raw.items()
            if k in allowed_keys
        }
        # Возвращаем результат
        return obj_class(**filtered_dict)

    def map_to_domain(self, presentation_obj: Struct, obj_class: type[T]) -> T:
        """
        Преобразует msgspec.Struct в доменный dataclass.

        :param presentation_obj: объект Struct
        :param obj_class: целевой dataclass-класс
        :return: экземпляр доменной модели
        """
        # Мапим презентацию в словарь
        obj_raw: dict = msgsp_asdict(presentation_obj)
        # Мапи словарь в домен
        domain_object: T = from_dict(obj_class, obj_raw)
        # Возвращаем результат
        return domain_object
