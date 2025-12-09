from dataclasses import asdict
from typing import TypeVar, Type

from dacite import from_dict
from msgspec.structs import Struct, asdict

T = TypeVar("T")


class ObjectMapper:
    
    def map_from_raw(self, data: dict, obj_class: Type[T]) -> T:
        domain_object = from_dict(obj_class, data)
        return domain_object
    
    def map_to_presentation(self, domain_obj: T, obj_class: Type[T]) -> T:
        pass
        # obj_raw: dict = asdict(domain_obj)
        # presentation_object: Struct = 
    
    def map_to_domain(self, presentation_obj: Struct, obj_class: Type[T]) -> T:
        obj_raw: dict = asdict(presentation_obj)
        domain_object: T = from_dict(obj_class, obj_raw)
        return domain_object