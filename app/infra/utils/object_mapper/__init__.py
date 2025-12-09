from typing import TypeVar, Type

from dacite import from_dict

T = TypeVar("T")


class ObjectMapper:
    
    def map_from_raw(self, data: dict, obj_class: Type[T]) -> T:
        domain_object = from_dict(obj_class, data)
        return domain_object
    
    def map_to_presentation(self, domain_obj: T, obj_class: Type[T]) -> T:
        pass
    
    def map_to_domain(self, presentation_obj: T, obj_class: Type[T]) -> T:
        pass