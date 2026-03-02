from pydantic import BaseModel
from typing import List,Optional
from datetime import datetime



class user_create_response(BaseModel):
    id : str
    username : str
    email : str
    first_name : str
    last_name : str
    created_at : datetime
    updated_at : Optional[datetime]= None
    review_count : Optional[int] = 0
    
class users_get_response_model(BaseModel) :
    count : int
    next : Optional[str] = None
    previous : Optional[str] = None
    results: List[user_create_response]
    


class user_create_request(BaseModel):
    username : str 
    email : str
    password : str
    first_name : str
    last_name :  str

class book(BaseModel):
    id : str
    title : str

class review(BaseModel):
    id : str
    book : book

class user_get_by_id_response(BaseModel):
    id : str
    username : str
    email : str
    first_name : str
    last_name : str
    created_at : datetime
    updated_at : Optional[datetime]= None
    review_count : Optional[int] = 0
    recent_reviews : Optional[List[review]] = None

class user_update_request(BaseModel):
    username : Optional[str] = None
    email : Optional[str] = None
    password : Optional[str] = None
    first_name : Optional[str] = None
    last_name : Optional[str] = None

class user_update_response(BaseModel):
    id : str
    username : str
    email : str
    first_name : str
    last_name : str
    created_at : datetime
    updated_at : Optional[datetime]= None
    review_count : Optional[int] = 0

class delete_response(BaseModel):
    message : str