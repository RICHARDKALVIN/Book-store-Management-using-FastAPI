from pydantic import BaseModel,Field
from typing import List,Optional 
from datetime import datetime,timezone



class auth_base(BaseModel):
    id : str
    name : str

class category_base(BaseModel):
    id : str
    name : str

class book_db_model(BaseModel):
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