# schema.py
from typing import Optional
from pydantic import BaseModel

class QueryInput(BaseModel):
    text :Optional[str] = None
    file_id: Optional[str] = None 
    

class QueryOutput(BaseModel):
    answer : str 
    
    
 