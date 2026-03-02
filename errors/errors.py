from fastapi.responses import JSONResponse

def invalidException(details : dict):

    return JSONResponse(
            status_code= 400,
            content={
                "error": "Bad Request",
                "message": "Invalid input data",
                "details": details
            }
        
    )

def notFoundException(details : str):

    return JSONResponse(
            status_code= 404,
            content={
                "error": "Not Found",
                "message": details
            }
        
    )
