from fastapi import Response,status
from model.pydantic.auth_model import loginAndRegisterRequest ,refreshTokenRequest
from motor.motor_asyncio import AsyncIOMotorDatabase
from errors.errors import invalidException,notFoundException
from security.auth_utils import getHashPassword,verifyPassword,createAccessToken,createRefreshToken
from jose import jwt
from jose.exceptions import ExpiredSignatureError,JWTError
import os
from dotenv import load_dotenv

load_dotenv()

SECURITY_KEY = os.getenv("SECURITY_KEY")
ALGORITHM = os.getenv("ALGORITHM")

async def register(response : Response, userDetails : loginAndRegisterRequest,db : AsyncIOMotorDatabase):
    authCollection = db["credentials"]
    existingUser = await authCollection.find_one({"user_name" : userDetails.user_name})

    if existingUser :
        return invalidException({"user_name" : f"user with user name {userDetails.user_name} already exist"})
    user_dict = userDetails.model_dump()
    user_dict["password"] = getHashPassword(user_dict["password"])
    inserted_id = await authCollection.insert_one(user_dict)
    response.status_code = status.HTTP_201_CREATED
    return {"message" : "user created !"}
    
        


async def login(response : Response , userDetails : loginAndRegisterRequest, db : AsyncIOMotorDatabase):
    authCollection = db["credentials"]
    tokenCollection =db["tokens"]
    existing_user = await authCollection.find_one({ "user_name" : userDetails.user_name})
    if not existing_user :
        return notFoundException(f"user with user name {userDetails.user_name} not exist")
    if not verifyPassword(userDetails.password,existing_user["password"]):
        return invalidException({"password" : "Incorrect password"})
    access_token = createAccessToken(existing_user["user_name"])
    refresh_token = createRefreshToken(existing_user["user_name"])

    token_insert = await tokenCollection.insert_one({
        "user_name" :  existing_user["user_name"],
        "refresh_token" : refresh_token
    })
     
    response.status_code = status.HTTP_200_OK
    return {
        "access_token" : access_token,
        "refresh_token" : refresh_token,
        "token_type" : "bearer"
    }

async def refresh(refreshTokenReq : refreshTokenRequest,db : AsyncIOMotorDatabase ):
    
    tokenCollection = db["tokens"]
    existing_token = await tokenCollection.find_one({"refresh_token" : refreshTokenReq.refreshToken})
    if not existing_token :
        return invalidException({"refreshToken" : "invalid refresh token"})
    
    try:
        decoded_payload = jwt.decode(refreshTokenReq.refreshToken,SECURITY_KEY,algorithms=ALGORITHM)
        
    except ExpiredSignatureError:
        return  invalidException({"refreshToken" : "Token expired please re-login"})
    
    if decoded_payload.get("type") != "refresh" :
        return invalidException({"refreshToken" : "Not a valid refresh token"})
    
    new_access_token = createAccessToken(existing_token["user_name"])
    new_refresh_token = createRefreshToken(existing_token["user_name"])

    await tokenCollection.delete_one({"refresh_token" : refreshTokenReq.refreshToken})

    token_insert =await tokenCollection.insert_one({
        "user_name" :  existing_token["user_name"],
        "refresh_token" : new_refresh_token
    })

    return {
        "access_token" : new_access_token,
        "refresh_token" : new_refresh_token,
        "token_type" : "bearer"
    }



    
