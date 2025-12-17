from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

engine = create_engine(
    str(settings.DATABASE_URL),
    pool_pre_ping=True,
    pool_size= settings.DB_POOl_SIZE,
    echo= True
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush= False,
    autocommit = False
)

class Base(DeclarativeBase):
    pass