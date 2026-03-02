from pydantic import BaseModel

class Token_Db_Model(BaseModel):
    user_name : str
    refresh_token : str