from pydantic import BaseModel

class NavigationResult(BaseModel):
    next_node_id: str
    reasoning: str
    response_to_user: str