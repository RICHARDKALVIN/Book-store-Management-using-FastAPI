
from datetime import timezone,datetime
from fastapi import Response,HTTPException,status
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


async def get_categories(db : AsyncIOMotorDatabase,response : Response ,limit : int = 50,offset : int = 0):
    categoryCollection = db["categories"]
    cursor = categoryCollection.find().skip(offset).limit(limit)
    result_list = [category async for category in cursor]
    for category in result_list:
        category["id"] = str(category["_id"])
        del category["_id"]
    count = len(result_list)
    next = None     
    if offset + limit < count:
        next = f"/categories/?limit={limit}&offset={offset + limit}"
    prev = None
    if offset > 0:
        new_prev_offset = max(0, offset - limit)
        prev = f"/categories/?limit={limit}&offset={new_prev_offset}"
    
    response.status_code = status.HTTP_200_OK
    return {
        "count": count,
        "next": next,
        "previous": prev,
        "results": result_list
        }

async def create_category(db : AsyncIOMotorDatabase,categoryDetail,response : Response):
    categoryCollection = db["categories"]
    existing_category = await categoryCollection.find_one({"name":categoryDetail.name})
    if existing_category:
        raise HTTPException(400,"Category with the same name already exists.") 
    
    result = await categoryCollection.insert_one(categoryDetail.model_dump())
    response.status_code = status.HTTP_201_CREATED
    return {
        "id": str(result.inserted_id),
        **categoryDetail.model_dump()
    }

async def get_category_by_id(db : AsyncIOMotorDatabase,category_id : str,response :Response):
    categoryCollection = db["categories"]
    bookCollection = db ["books"]

    if not ObjectId.is_valid(category_id):
        raise HTTPException(400,"Invalid category ID format")
    
    category = await categoryCollection.find_one({"_id": ObjectId(category_id)})

    if not category:
        raise HTTPException(404,"Category not found")

    cursor = bookCollection.find({"categories.id" : category_id}).sort("average_rating", -1).limit(5)
    
    category["top_books"] = [books async for books in cursor]

   
    
    category["id"] = str(category["_id"])
    del category["_id"]

    response.status_code = status.HTTP_200_OK
    return category

async def update_category(db : AsyncIOMotorDatabase,category_id : str,category_request,response : Response):
    
    categoryCollection = db["categories"]
    if not ObjectId.is_valid(category_id):
        raise HTTPException(400,"Invalid category ID format")
    
    existing_category = await categoryCollection.find_one({"_id": ObjectId(category_id)})
    if not existing_category:
        raise HTTPException(404,"Category not found")
    
    update_data = {k: v for k, v in category_request.model_dump().items() if v is not None}
    if update_data:
        update_data["updated_at"] = datetime.now(timezone.utc)
        await categoryCollection.update_one({"_id": ObjectId(category_id)}, {"$set": update_data})
        search_result = await categoryCollection.find_one({"_id" : ObjectId(category_id)})
        search_result["id"] = str(search_result["_id"])
        del search_result["_id"]

        response.status_code = status.HTTP_200_OK
        return search_result
    else :
        raise HTTPException(400,"Request with no feilds cannot processed")

async def delete_category(db : AsyncIOMotorDatabase,category_id : str,response : Response):
    categoryCollection = db["categories"]
    if not ObjectId.is_valid(category_id):
        raise HTTPException(400,"Invalid category ID format")
    
    existing_category = await categoryCollection.find_one({"_id": ObjectId(category_id)})
    if not existing_category:
        raise HTTPException(404,"Category not found")
    
    if existing_category.get("book_count",0) > 0:
        raise HTTPException(409,"Cannot delete category with associated books")
    
    await categoryCollection.delete_one({"_id": ObjectId(category_id)})

    response.status_code = status.HTTP_200_OK
    return {"message": "Category deleted successfully"}