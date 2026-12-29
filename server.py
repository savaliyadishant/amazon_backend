from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from db import get_db
from decimal import Decimal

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
    result = db.execute(query, seller.model_dump())
    db.commit()
    return {"seller_id": result.scalar()}

@app.get("/sellers/{seller_id}")
def get_seller(seller_id: int, db: Session = Depends(get_db)):
    query = text("SELECT * FROM seller WHERE seller_id = :seller_id")
    result = db.execute(query, {"seller_id": seller_id})
    row = result.mappings().first()
    if row is None:
        raise HTTPException(status_code=404, detail="Seller not found")
    return row


@app.put("/sellers/{seller_id}")
def update_seller(seller_id: int, seller: SellerCreate, db: Session = Depends(get_db)):
    query = text(
        "UPDATE seller SET name = :name, email_id = :email_id, phone_no = :phone_no WHERE seller_id = :seller_id"
    )
    result = db.execute(query, {**seller.model_dump(), "seller_id": seller_id})
    db.commit()
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Seller not found")
    return {"message": "Seller updated successfully"}

@app.delete("/sellers/{seller_id}")
def delete_seller(seller_id: int, db: Session = Depends(get_db)):
    query = text("DELETE FROM seller WHERE seller_id = :seller_id")
    result = db.execute(query, {"seller_id": seller_id})
    db.commit()
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Seller not found")
    return {"message": "Seller deleted successfully"}

class CategoryCreate(BaseModel):
    name: str

@app.post("/categories",status_code=201)
def create_category(category: CategoryCreate, db: Session = Depends(get_db)):
    query = text(
        "INSERT INTO category (name) VALUES (:name) RETURNING category_id"
    )
    result = db.execute(query, category.model_dump())
    db.commit()
    return {"category_id": result.scalar()}

@app.delete("/categories/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    query = text("DELETE FROM category WHERE category_id = :category_id")
    result = db.execute(query, {"category_id": category_id})
    db.commit()
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Category not found")
    return {"message": "Category deleted successfully"}

@app.get("/list_categories")
def list_categories(db: Session = Depends(get_db)):
    query = text("select * from category order by category_id")
    result = db.execute(query)
    row = result.mappings().all()
    return row

class ProductCreate(BaseModel):
    name: str
    price: Decimal
    seller_id: int
    category_id: int


@app.get("/products")
def list_products(db: Session = Depends(get_db)):
    query = text("SELECT * FROM product ORDER BY product_id")
    result = db.execute(query)
    rows = result.mappings().all()
    return rows


@app.post("/products", status_code=201)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    query = text(
        "INSERT INTO product (name, price, seller_id, category_id) "
        "VALUES (:name, :price, :seller_id, :category_id) "
        "RETURNING product_id"
    )
    result = db.execute(query, product.model_dump())
    db.commit()
    return {"product_id": result.scalar()}
