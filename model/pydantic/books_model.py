from pydantic import BaseModel ,Field
from typing import Optional
from datetime import datetime, timezone
from typing import List


class auth_base(BaseModel):
    id : str
    name : str

class category_base(BaseModel):
    id : str
    name : str

class BooksCreateResponse(BaseModel):
    id :str
    title : str
    isbn : str
    publication_date : datetime
    description : Optional[str] = None
    page_count : int
    language : str
    author_id : auth_base
    categories : List[category_base]
    average_rating : Optional[float] = None
    created_at : datetime = Field(default_factory=lambda: datetime.now(timezone.utc))   
    updated_at : Optional[datetime] = None


class BooksGetResponse(BaseModel):
    count: int
    next: Optional[str] = None
    previous: Optional[str] = None
    results: list[BooksCreateResponse]

class BooksCreateRequest(BaseModel):
    title : str
    isbn : str
    publication_date : datetime
    description : Optional[str] = None
    page_count : int
    language : str
    author_id : auth_base
    category_ids : List[category_base]

class BooksGetByIdResponse(BaseModel):
    id : str
    title : str
    isbn : str
    publication_date : datetime
    description : Optional[str] = None
    page_count : int
    language : str
    author_id : auth_base
    categories : List[category_base]
    average_rating : Optional[float] = None
    created_at : datetime  
    updated_at : Optional[datetime] = None

class BooksUpdateRequest(BaseModel):
    title : Optional[str] = None
    isbn : Optional[str] = None
    publication_date : Optional[datetime] = None
    description : Optional[str] = None
    page_count : Optional[int] = None
    language : Optional[str] = None
    author_id : Optional[str] = None
    category_ids : Optional[List[str]] = None

class BooksUpdateResponse(BaseModel):
    id : str
    title : str
    isbn : str
    publication_date : datetime
    description : Optional[str] = None
    page_count : int
    language : str
    author_id : auth_base
    categories : List[category_base]
    average_rating : Optional[float] = None
    created_at : datetime  
    updated_at : datetime


class BooksDeleteResponse(BaseModel):
    message : str



