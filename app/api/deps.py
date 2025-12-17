from app.core.database import SessionLocal
from typing import Generator, Annotated
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status,Security

def get_db() -> Generator[Session , None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
DBDep = Annotated[Session,Depends(get_db)]
