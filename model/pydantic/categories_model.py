from pydantic import BaseModel
from typing import List,Optional
from datetime import datetime



class category_create_request(BaseModel):
    name : str
    description : Optional[str] = None  

class category_create_response(BaseModel):
    id : str
    name : str
    description : Optional[str] = None
    book_count : int = 0
    created_at : datetime
    updated_at : Optional[datetime] = None

class category_get_response(BaseModel):
    count : int
    next : Optional[str] = None
    previous : Optional[str] = None
    results : List[category_create_response]

class auth_base(BaseModel):
    id : str
    name : str

class book_base(BaseModel):
    id : str
    title : str
    author : auth_base
    average_rating : Optional[float] = None

class category_get_by_id_response(BaseModel):
    id : str
    name : str
    description : Optional[str] = None
    book_count : int = 0
    top_books :Optional[List[book_base]] = None
    created_at : datetime
    updated_at : Optional[datetime] = None

class category_update_request(BaseModel):
    name : Optional[str] = None
    description : Optional[str] = None

class category_update_response(BaseModel):
    id : str
    name : str
    description : Optional[str] = None
    book_count : int = 0
    created_at : datetime
    updated_at : datetime