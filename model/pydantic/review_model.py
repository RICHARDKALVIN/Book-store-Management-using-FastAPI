from pydantic import BaseModel
from typing import List,Optional
from datetime import datetime



class review_create_request(BaseModel):
    rating : float
    title : str
    content : str

class user_base(BaseModel):
    id : str
    username : str
    first_name : str
    last_name : str

class review_response(BaseModel):
    id : str
    book_id : str
    user: user_base
    rating : float
    title : str
    content : str
    created_at : datetime
    updated_at : Optional[datetime] = None

class reviews_update_request(BaseModel):
    rating : Optional[int] = None
    title : Optional[str] = None
    content : Optional[str] = None

class reviews_update_response(BaseModel):
    id : str
    book_id : str
    user: user_base
    rating : float
    title : str
    content : str
    created_at : datetime
    updated_at : datetime

class reviews_get_response(BaseModel):
    count : Optional[int] = 0
    next : Optional[str] = None
    previous : Optional[str] = None
    results : Optional[List[review_response]] = None



class get_review_by_id_response(BaseModel):
    id : str
    book_id : str
    user: user_base
    rating : float
    title : str
    content : str
    created_at : datetime
    updated_at : Optional[datetime] = None

class delete_review_response(BaseModel):
    message : str   