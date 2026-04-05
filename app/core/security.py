from fastapi import Header, HTTPException
from fastapi import Depends

def get_current_user(x_role: str = Header(...)):
    if x_role not in ["viewer", "analyst", "admin"]:
        raise HTTPException(status_code=400, detail="Invalid role")
    
    return {"role": x_role}


def require_role(roles: list):
    def checker(user=Depends(get_current_user)):
        if user["role"] not in roles:
            raise HTTPException(status_code=403, detail="Forbidden")
        return user
    return checker