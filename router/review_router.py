from fastapi import APIRouter, Depends,Response
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from database import get_database
from model.db.review_model import review_db_model
from model.pydantic.review_model import delete_review_response, review_create_request, review_response, reviews_get_response,  get_review_by_id_response ,reviews_update_request,reviews_update_response
from service import review_service
from security.deps import get_current_user



review_router =APIRouter(tags=["reviews"])

@review_router.get("/books/{book_id}/reviews",response_model= reviews_get_response)
async def get_reviews_by_book_id(book_id : str,response : Response ,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user),limit: Optional[int] = 20 , offset : Optional[int] =0 ,rating : Optional[float] = 0.0 ,order_by: Optional[str] = "newest"):
    return await review_service.get_reviews_by_book_id(db,response,book_id,limit,offset,rating,order_by)

@review_router.post("/books/{book_id}/reviews/{user_id}",response_model = review_response)
async def create_review(response : Response,book_id : str , user_id : str, user_request : review_create_request ,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    
    return await review_service.create_review(db,book_id,user_id,user_request,response)

@review_router.get("/books/{book_id}/reviews/{review_id}",response_model = get_review_by_id_response)
async def get_review_by_id(response : Response ,book_id : str, review_id : str,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await review_service.get_review_by_id(db,book_id,review_id,response)

@review_router.put("/books/{book_id}/reviews/{review_id}",response_model = reviews_update_response )
async def update_review(response : Response ,book_id : str, review_id : str, user_request : reviews_update_request ,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await review_service.update_review(db,book_id,review_id,user_request,response)

@review_router.delete("/books/{book_id}/reviews/{review_id}",response_model = delete_review_response)
async def delete_review(response : Response ,book_id : str, review_id : str,db : AsyncIOMotorDatabase = Depends(get_database),current_user : str = Depends(get_current_user)):
    return await review_service.delete_review(db,book_id,review_id,response)