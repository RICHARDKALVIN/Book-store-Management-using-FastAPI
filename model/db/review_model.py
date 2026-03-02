
from pydantic import BaseModel, Field
from datetime import datetime, timezone



class user_base(BaseModel):
    id : str
    username : str
    first_name : str
    last_name : str

class review_db_model(BaseModel):

    book_id : str
    user: user_base
    rating : float
    title : str
    content : str
    created_at : datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at : datetime = Field(default_factory=lambda: datetime.now(timezone.utc))