from core.constants.user import UserRole
from domain.user.model import User


class TextDeleteQuery:
    
    def get(
        self, 
        user: User,
        document_id: int,
    ) -> dict[str, dict[str, int]]:
        
        base_query: dict[str, dict[str, int]] =  {
            "term": {
                "document_id": document_id,
            }
        }
        
        if user.role != UserRole.ADMINISTRATOR:
            base_query["term"]["created_by"] = user.id
            
        return base_query