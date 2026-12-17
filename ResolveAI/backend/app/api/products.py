from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from app.db.session import get_db
from app.models.product import Product
from app.schemas.product import ProductResponse

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("/categories", response_model=List[str], summary="List distinct product categories")
def get_categories(db: Session = Depends(get_db)):
    results = db.query(Product.category).distinct().all()
    categories = sorted([r[0] for r in results if r[0]])
    return categories

@router.get("", response_model=List[ProductResponse], summary="List products with filtering, search, and sorting")
def list_products(
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    sort: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(Product)

    if category and category.strip() and category.strip().lower() != "all":
        cat_norm = category.strip().lower()
        query = query.filter(func.lower(Product.category) == cat_norm)

    if search and search.strip():
        term = f"%{search.strip().lower()}%"
        query = query.filter(
            or_(
                func.lower(Product.name).ilike(term),
                func.lower(Product.description).ilike(term),
                func.lower(Product.category).ilike(term)
            )
        )

    if sort == "price_asc":
        query = query.order_by(Product.price.asc())
    elif sort == "price_desc":
        query = query.order_by(Product.price.desc())
    elif sort == "rating":
        query = query.order_by(Product.rating.desc())
    else:
        query = query.order_by(Product.id.asc())

    offset = (page - 1) * limit
    products = query.offset(offset).limit(limit).all()
    return products

@router.get("/{product_id}", response_model=ProductResponse, summary="Retrieve a single product")
def get_product(product_id: str, db: Session = Depends(get_db)):
    prod = db.query(Product).filter(Product.id == product_id).first()
    if not prod:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product '{product_id}' not found.")
    return prod
