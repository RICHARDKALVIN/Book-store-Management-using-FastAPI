from fastapi import APIRouter,Response,Depends
from model.pydantic.auth_model import loginAndRegisterRequest ,refreshTokenRequest,Token_Response
from service import auth_service
from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi.security import OAuth2PasswordRequestForm
from database import get_database

auth_router = APIRouter(prefix="/auth",tags=["authentication"])

@auth_router.post("/register")
async def register(response : Response, userDetails : loginAndRegisterRequest, db : AsyncIOMotorDatabase = Depends(get_database)):
    return await auth_service.register(response ,userDetails,db)

@auth_router.post("/login",response_model=Token_Response)
async def login(response : Response, form_data: OAuth2PasswordRequestForm = Depends(), db : AsyncIOMotorDatabase = Depends(get_database)):
    return await auth_service.login(response,loginAndRegisterRequest(user_name = form_data.username,password= form_data.password),db)

@auth_router.post("/refresh",response_model=Token_Response)
async def refresh( refreshToken : refreshTokenRequest ,db : AsyncIOMotorDatabase = Depends(get_database)):
    return await auth_service.refresh( refreshToken,db)






