from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from db import get_db

app = FastAPI()


class SellerCreate(BaseModel):
    name: str
    email_id: str
    phone_no: str | None = None

@app.get("/sellers")
def list_sellers(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT * FROM seller ORDER BY seller_id"))
    return [dict(row) for row in result.mappings()]

@app.post("/sellers",status_code=201)
def create_seller(seller: SellerCreate, db: Session = Depends(get_db)):
    query = text(
        "INSERT INTO seller (name, email_id, phone_no) VALUES (:name, :email_id, :phone_no) RETURNING seller_id"
    )
    result = db.execute(query, seller.dict())
    db.commit()
    return {"seller_id": result.scalar()}