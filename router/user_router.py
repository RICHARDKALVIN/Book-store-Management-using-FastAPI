from fastapi import APIRouter,Depends,Response
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from model.db.user_model import user_db_model
from service import user_service
from database import get_database
from model.pydantic.users_model import user_create_response, user_get_by_id_response, user_update_response, users_get_response_model ,user_create_request,user_update_request,delete_response
from security.deps import get_current_user

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/",response_model= users_get_response_model)
async def get_Users(response : Response, db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user) ,limit: Optional [int] = 20 , offset : Optional [int] =0 , search : Optional[str] = None):
    return await user_service.get_users(db,response,limit ,offset,search)

@router.post("/",response_model= user_create_response)
async def create_user(response : Response ,userDetail : user_create_request,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    user_model = user_db_model(**userDetail.model_dump())
    return await user_service.create_user(db,user_model,response)

@router.get("/{user_id}",response_model= user_get_by_id_response)
async def get_user_by_id(response : Response ,user_id : str,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await user_service.get_user_by_id(db,user_id,response)
    
@router.put("/{user_id}",response_model= user_update_response)
async def update_user(response : Response ,user_id : str,user_request : user_update_request,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await user_service.update_user(db,user_id,user_request,response)

@router.delete("/{user_id}",response_model= delete_response )
async def delete_user(response : Response ,user_id : str,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await user_service.delete_user(db,user_id,response)