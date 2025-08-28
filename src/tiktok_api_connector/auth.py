from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .config import settings

security = HTTPBearer()


async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    if not settings.mesh_bearer_secret:
        raise HTTPException(
            status_code=500,
            detail="Server configuration error: MESH_BEARER_SECRET not set"
        )
    
    if credentials.credentials != settings.mesh_bearer_secret:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )
    
    return credentials.credentials