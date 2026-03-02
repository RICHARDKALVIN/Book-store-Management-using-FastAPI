from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime, timezone

class category_db_model(BaseModel):
    name : str
    description : Optional[str] = None
    book_count : int = 0
    created_at : datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at : Optional[datetime] = None