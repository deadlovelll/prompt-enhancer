from dataclasses import asdict
from typing import TypeVar

from dacite import from_dict
from msgspec.structs import Struct
from msgspec.structs import asdict as msgsp_asdict

T = TypeVar("T")
TT = TypeVar("TT", bound=Struct)


class ObjectMapper:

    def map_from_raw(self, data: dict, obj_class: type[T]) -> T:
        domain_object = from_dict(obj_class, data)
        return domain_object

    def map_to_presentation(self, domain_obj: T, obj_class: type[TT]) -> TT:
        obj_raw: dict = asdict(domain_obj)
        allowed_keys = obj_class.__annotations__.keys()
        filtered_dict = {
            k: v for k, v in obj_raw.items() 
            if k in allowed_keys
        }
        return obj_class(**filtered_dict)

    def map_to_domain(self, presentation_obj: Struct, obj_class: type[T]) -> T:
        obj_raw: dict = msgsp_asdict(presentation_obj)
        domain_object: T = from_dict(obj_class, obj_raw)
        return domain_object
