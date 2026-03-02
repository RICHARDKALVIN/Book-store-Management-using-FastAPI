from pydantic import BaseModel

class loginAndRegisterRequest(BaseModel):
    user_name : str
    password : str

class Token_Response(BaseModel):
    access_token : str
    refresh_token : str
    token_type : str

class refreshTokenRequest(BaseModel):
    refreshToken : str

