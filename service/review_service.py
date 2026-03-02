
from datetime import timezone ,datetime
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from fastapi import HTTPException,status,Response

from model.pydantic.review_model import user_base
from model.db.review_model import review_db_model

async def get_reviews_by_book_id(db : AsyncIOMotorDatabase,response :Response, book_id : str, limit : Optional[int] =20, offset : Optional[int] =0, rating : Optional[float] = 0.0, order_by : Optional[str] ="newest"):

    reviewsCollection = db["reviews"]

    if not ObjectId.is_valid(book_id):
        raise HTTPException(400,"Invalid book ID format")

    if order_by not in ["newest", "oldest"]:
        raise HTTPException(400,"Invalid order_by value")

    if rating is not None and not (0.0 <= rating <= 5.0):
        raise HTTPException(400,"Invalid rating value")

    book_object_id = ObjectId(book_id)

    sort_order = -1 if order_by == "newest" else 1

    query = {"book_id": book_object_id}

    if rating is not None:
        query["rating"] = {"$gte": rating}

    total = await reviewsCollection.count_documents(query)

    cursor = (
        reviewsCollection
        .find(query)
        .sort("created_at", sort_order)
        .skip(offset)
        .limit(limit)
    )

    result_list = [review async for review in cursor]

    next = None
    if offset + limit < total:
        next = f"/books/{book_id}/reviews?limit={limit}&offset={offset + limit}&order_by={order_by}"

    prev = None
    if offset > 0:
        prev_offset = max(0, offset - limit)
        prev = f"/books/{book_id}/reviews?limit={limit}&offset={prev_offset}&order_by={order_by}"
    
    response.status_code = status.HTTP_200_OK
    return {
        "count": total,
        "next": next,
        "previous": prev,
        "results": result_list
    }

async def create_review(db : AsyncIOMotorDatabase, book_id : str,user_id : str, userRequest,response :Response):



    bookCollection = db["books"]
    reviewsCollection = db["reviews"]
    userCollection = db["users"]
    if not ObjectId.is_valid(book_id):
        raise HTTPException(400,"Invalid book ID format")
    book = await bookCollection.find_one({"_id": ObjectId(book_id)})
    if not book:
        raise HTTPException(404,"Book not found")
    
    user = await userCollection.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(404,"User not found")
    
    base = user_base(id=user_id, username=user["username"] , first_name=user["first_name"], last_name=user["last_name"])
    reviewDetail =  review_db_model(**userRequest.model_dump(),book_id=book_id , user = base.model_dump())
    
    result = await reviewsCollection.insert_one(reviewDetail.model_dump())

    book_review_count = await reviewsCollection.count_documents({"book_id": book_id})   

    current_avearage_rating = book.get("average_rating") or 0.0
    new_average_rating = (current_avearage_rating * (book_review_count - 1) + reviewDetail.rating) / book_review_count

    await bookCollection.update_one({"_id": ObjectId(book_id)}, {"$set": {"average_rating": new_average_rating, "review_count": book_review_count}})
    await userCollection.update_one({"_id": ObjectId(user_id)},{"$inc": {"review_count": 1}})
    
    response.status_code = status.HTTP_200_OK
    return {
        "id": str(result.inserted_id),
        **reviewDetail.model_dump()
    }

async def get_review_by_id(db : AsyncIOMotorDatabase, book_id : str, review_id : str,response :Response):

    reviewsCollection = db["reviews"]

    if not ObjectId.is_valid(book_id):
        raise HTTPException(400,"Invalid book ID format")
    if not ObjectId.is_valid(review_id):
        raise HTTPException(400,"Invalid review ID format")
    
    review = await reviewsCollection.find_one({"_id": ObjectId(review_id), "book_id": book_id})
    if not review:
        raise HTTPException(404,"Review not found")
    
    review["id"] = str(review["_id"])
    del review["_id"]

    return review

async def update_review(db : AsyncIOMotorDatabase, book_id : str, review_id : str, review_request,response :Response):
    reviewsCollection = db["reviews"]

    if not ObjectId.is_valid(book_id):
        raise HTTPException(400,"Invalid book ID format")
    if not ObjectId.is_valid(review_id):
        raise HTTPException(400,"Invalid review ID format")
    
    existing_review = await reviewsCollection.find_one({"_id": ObjectId(review_id), "book_id": book_id})
    if not existing_review:
        raise HTTPException(404,"Review not found")
    
    update_data = {k: v for k, v in review_request.model_dump().items() if v is not None}
    if update_data:
        update_data["updated_at"] = datetime.now(timezone.utc)
        await reviewsCollection.update_one({"_id": ObjectId(review_id)}, {"$set": update_data})
        updated_review = await reviewsCollection.find_one({"_id": ObjectId(review_id)})
        updated_review["id"] = str(updated_review["_id"])
        del updated_review["_id"]
        response.status_code = status.HTTP_200_OK
        return updated_review
    else:
        existing_review["id"] = str(existing_review["_id"])
        del existing_review["_id"]
        response.status_code = status.HTTP_200_OK
        return existing_review

async def delete_review(db : AsyncIOMotorDatabase, book_id : str, review_id : str,response :Response):
    reviewsCollection = db["reviews"]

    if not ObjectId.is_valid(book_id):
        raise HTTPException(400,"Invalid book ID format")
    if not ObjectId.is_valid(review_id):
        raise HTTPException(400,"Invalid review ID format")
    
    existing_review = await reviewsCollection.find_one({"_id": ObjectId(review_id), "book_id": book_id})
    if not existing_review:
        raise HTTPException(404,"Review not found")
    
    await reviewsCollection.delete_one({"_id": ObjectId(review_id)})
    response.status_code = status.HTTP_200_OK
    return {
        "message": f"Review with ID {review_id} deleted successfully"
    }