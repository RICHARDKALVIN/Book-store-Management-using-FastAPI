from pydantic import BaseModel,Field
from datetime import datetime, timezone
from typing import Optional


class user_db_model(BaseModel):
    username : str
    password : str
    email : str
    first_name : str
    last_name : str
    created_at : datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at : Optional[datetime] = None
    review_count : int = 0

