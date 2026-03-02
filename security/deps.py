from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from dotenv import load_dotenv
import os
from errors.errors import invalidException

from database import get_database
from motor.motor_asyncio import AsyncIOMotorDatabase

load_dotenv()

SECURITY_KEY = os.getenv("SECURITY_KEY")
ALGORITHM = os.getenv("ALGORITHM")

oauth_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_current_user(token : str = Depends(oauth_scheme) , db : AsyncIOMotorDatabase = Depends(get_database)):

    credentialsCollection = db["credentials"]

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
        token, 
        SECURITY_KEY,algorithms= ALGORITHM        
    )
    except JWTError:
        raise credentials_exception
    
    if payload.get("type") != "access" :
        return invalidException({"accessToken" : "Not a valid type of Token"})
    
    user_name = payload.get("sub")

    existing_user =await credentialsCollection.find_one({"user_name" : user_name})

    if not existing_user :
        raise credentialsCollection

    return existing_user["user_name"]
