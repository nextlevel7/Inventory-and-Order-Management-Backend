from fastapi import FastAPI,Depends
from app.core.security import verify_api_key
from app.core.database import engine,Base
from app.models import item, order_item
from app.models import order
from app.api import items



Base.metadata.create_all(bind=engine)
app = FastAPI(title= "Inventory & Orders API", dependencies=[Depends(verify_api_key)])
app.include_router(items.router)

@app.get("/health")
def health():
    return {"status" : "ok"}