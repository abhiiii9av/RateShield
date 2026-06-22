from datetime import datetime
from pydantic import BaseModel


class ApiClientCreate(BaseModel):
    name:str

class ApiClientResponse(BaseModel):
    id:str
    name:str
    api_key:str
    created_at:datetime

    model_config = {"from_attributes":True}