from fastapi import HTTPException

def not_found(message="Resource not found"):
    raise HTTPException(
        status_code=404,
        detail={
            "error": "NOT_FOUND",
            "message": message
        }
    )

def bad_request(message="Bad request"):
    raise HTTPException(
        status_code=400,
        detail={
            "error": "BAD_REQUEST",
            "message": message
        }
    )

def forbidden(message="Forbidden"):
    raise HTTPException(
        status_code=403,
        detail={
            "error": "FORBIDDEN",
            "message": message
        }
    )