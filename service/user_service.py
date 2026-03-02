
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime, timezone 
from bson import ObjectId   
from fastapi import Response,status,HTTPException

async def get_users(db : AsyncIOMotorDatabase,response : Response ,limit : int = 20,offset : int = 0,search : str = None):

    userCollection = db["users"]
    if search and search != "None":
        cursor =  userCollection.find({
            "$or" : [
                {"username" : {"$regex" :search,"$options" : "i"}},
                {"email" : {"$regex" : search,"$options" : "i"}}

            ]
        }).skip(offset).limit(limit)
    else :
        cursor = userCollection.find({}).skip(offset).limit(limit)

    result_list = [users async for users in cursor]
    
    for user in result_list:
        user["id"] = str(user["_id"])
        del user["_id"]
        del user["password"]

    count = len(result_list)
    next = None

    prev = None

    response.status_code = status.HTTP_200_OK
    return {
        "count": count,
        "next": next,
        "previous": prev,
        "results": result_list
        }

async def create_user(db : AsyncIOMotorDatabase,userDetail,response : Response):

    userCollection = db["users"]
    existing_user = await userCollection.find_one({"$or":[{"username":userDetail.username},{"email":userDetail.email}]})
    if existing_user:
        raise HTTPException(400,"User with the same username or email already exists.")
    
    result = await userCollection.insert_one(userDetail.model_dump())

    response.status_code = status.HTTP_200_OK
    return {
        "id" : str(result.inserted_id),
        **userDetail.model_dump()
    }

async def get_user_by_id(db : AsyncIOMotorDatabase,user_id : str,response :Response):
    userCollection = db["users"]
    if not ObjectId.is_valid(user_id):
        raise HTTPException(400,"Invalid user ID format")
    
    user = await userCollection.find_one({"_id": ObjectId(user_id) })
    if not user:
        raise HTTPException(404,"User not found")
    
    user["id"] = str(user["_id"])
    del user["_id"]
    del user["password"]

    return user

async def update_user(db : AsyncIOMotorDatabase,user_id : str,user_request,response : Response):
    userCollection = db["users"]
    if  ObjectId.is_valid(user_id):
        existing_user = await userCollection.find_one({ "_id": ObjectId(user_id)})
        if not existing_user:
            raise HTTPException(404,"User not found")
        update_data = {k: v for k, v in user_request.model_dump().items() if v is not None}
        update_data["updated_at"] = datetime.now(timezone.utc)
        if update_data: 
            await userCollection.update_one({"_id": ObjectId(user_id)}, {"$set": update_data})
            search_result = await userCollection.find_one({"_id" : ObjectId(user_id)})
            search_result["id"] = str(search_result["_id"])
            del search_result["_id"]
            response.status_code = status.HTTP_200_OK
            return search_result
        else :
            raise HTTPException(400,"needed valid update request")

async def delete_user(db : AsyncIOMotorDatabase,user_id : str, response :Response):
    userCollection = db["users"]
    if  ObjectId.is_valid(user_id):
        existing_user = await userCollection.find_one({ "_id": ObjectId(user_id)})
        if not existing_user:
            raise HTTPException(404,"User not found")
        await userCollection.delete_one({"_id": ObjectId(user_id)})

        response.status_code = status.HTTP_200_OK
        return {
            "message" : f"user deleted {user_id}" 
        }
    else :
        raise HTTPException(400,"Not a valid id")

