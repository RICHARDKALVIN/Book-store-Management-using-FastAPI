from pydantic import BaseModel
from typing import List,Optional
from datetime import  datetime


class author_create_response(BaseModel):
    id : str
    name : str
    biography : Optional[str] = None
    birth_date : datetime
    death_date : Optional[datetime] = None
    country : str
    book_count: int
    created_at : datetime
    updated_at : Optional[datetime] = None

class authors_get_response(BaseModel):
    count : int
    next : Optional[str] = None 
    previous : Optional[str] = None
    results : List[author_create_response]

class author_create_request(BaseModel):
    name : str
    biography : Optional[str] = None
    birth_date : datetime
    death_date : Optional[datetime] = None
    country : str

class book_base_model(BaseModel):
    id : int
    title : str
    isbn : int
    publication_date : datetime

class author_get_by_id_response(BaseModel):
    id : str
    name : str
    biography : Optional[str] = None
    birth_date : datetime
    death_date : Optional[datetime] = None
    country : str
    books : List[book_base_model]
    created_at : datetime
    updated_at : Optional[datetime] = None

class author_update_request(BaseModel):
    name : Optional[str] = None
    biography : Optional[str] = None
    birth_date : datetime
    death_date : Optional[datetime] = None
    country : Optional[str] = None

class author_update_response(BaseModel):
    id : str
    name : str
    biography : Optional[str] = None
    birth_date : Optional[datetime] = None
    death_date : Optional[datetime] = None
    country : str
    book_count: int
    created_at : datetime
    updated_at : datetime

class author_update_request(BaseModel):
    name : Optional[str] = None
    biography : Optional[str] = None
    birth_date :Optional[datetime] = None
    death_date : Optional[datetime] = None
    country : Optional[str] = None

class author_update_response(BaseModel):
    id : str
    name : str
    biography : Optional[str] = None
    birth_date : datetime
    death_date : Optional[datetime] = None
    country : str
    book_count: int
    created_at : datetime
    updated_at : datetime

class delete_response(BaseModel):
    message : str