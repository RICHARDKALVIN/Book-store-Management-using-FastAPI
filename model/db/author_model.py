
from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime, timezone ,date
from typing import Optional


class author_db_model(BaseModel):
    name : str
    biography : Optional[str] = None
    birth_date : datetime
    death_date : Optional[datetime] = None
    country : str
    book_count: int = 0
    created_at : datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at : Optional[datetime] = None