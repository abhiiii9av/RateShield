import secrets

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.models.api_client import ApiClient
from app.schemas.api_client import ApiClientCreate, ApiClientResponse

router = APIRouter(prefix="/clients", tags = ["clients"])

@router.post("", response_model=ApiClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(payload: ApiClientCreate, db: Session = Depends(get_db)):
    api_key = f"rs_{secrets.token_hex(24)}"

    client = ApiClient(
        name = payload.name,
        api_key = api_key,
    )

    db.add(client)
    db.commit()
    db.refresh(client)

    return client