from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from app.db.session import get_db
from app.models.product import Product
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
)
from app.utils.deps import require_admin

router = APIRouter(prefix="/products", tags=["Products"])

@router.get(
    "/categories",
    response_model=List[str],
    summary="List available product categories"
)
def get_categories(db: Session = Depends(get_db)):
    """Fetch distinct product categories currently available in the catalogue."""
    results = db.query(Product.category).distinct().all()
    categories = sorted([r[0] for r in results if r[0]])
    return categories

@router.get(
    "",
    response_model=List[ProductResponse],
    summary="List products with filtering, search, and pagination"
)
def list_products(
    response: Response,
    search: Optional[str] = Query(None, description="Search term for product name or description"),
    category: Optional[str] = Query(None, description="Filter by category name"),
    sort: Optional[str] = Query(None, description="Sort order: price_asc, price_desc, rating, newest"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(50, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """Retrieve products from catalogue with optional search, category filter, and sorting.
    Supports pagination headers and returns an array for direct frontend compatibility.
    """
    query = db.query(Product)

    # Category filter
    if category and category.strip():
        cat_norm = category.strip().lower()
        query = query.filter(func.lower(Product.category) == cat_norm)

    # Search filter (name or description)
    if search and search.strip():
        term = f"%{search.strip().lower()}%"
        query = query.filter(
            or_(
                func.lower(Product.name).ilike(term),
                func.lower(Product.description).ilike(term),
                func.lower(Product.category).ilike(term)
            )
        )

    # Sorting
    if sort == "price_asc":
        query = query.order_by(Product.price.asc())
    elif sort == "price_desc":
        query = query.order_by(Product.price.desc())
    elif sort == "rating":
        query = query.order_by(Product.rating.desc())
    elif sort == "newest":
        query = query.order_by(Product.created_at.desc())
    else:
        query = query.order_by(Product.id.asc())

    # Total count for pagination headers
    total_count = query.count()
    total_pages = (total_count + limit - 1) // limit if total_count > 0 else 1

    # Pagination slice
    offset = (page - 1) * limit
    products = query.offset(offset).limit(limit).all()

    # Set pagination headers
    response.headers["X-Total-Count"] = str(total_count)
    response.headers["X-Page"] = str(page)
    response.headers["X-Limit"] = str(limit)
    response.headers["X-Total-Pages"] = str(total_pages)

    return products

@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Get single product details"
)
def get_product(
    product_id: str,
    db: Session = Depends(get_db)
):
    """Retrieve a single product by its unique product ID."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID '{product_id}' was not found."
        )
    return product

@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new product (Admin only)"
)
def create_product(
    product_in: ProductCreate,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin)
):
    """Create a new product catalogue entry. Requires admin authentication."""
    existing = db.query(Product).filter(Product.id == product_in.id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Product with ID '{product_in.id}' already exists."
        )

    product = Product(
        id=product_in.id,
        name=product_in.name,
        category=product_in.category,
        description=product_in.description,
        price=product_in.price,
        formatted_price=product_in.formatted_price,
        image=product_in.image,
        in_stock=product_in.in_stock,
        rating=product_in.rating
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

@router.patch(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Update product details (Admin only)"
)
def update_product(
    product_id: str,
    product_in: ProductUpdate,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin)
):
    """Update an existing product's attributes. Requires admin authentication."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID '{product_id}' was not found."
        )

    if product_in.name is not None:
        product.name = product_in.name
    if product_in.category is not None:
        product.category = product_in.category
    if product_in.description is not None:
        product.description = product_in.description
    if product_in.price is not None:
        product.price = product_in.price
        product.formatted_price = f"₹{product.price:,.0f}" if product.price.is_integer() else f"₹{product.price:,.2f}"
    if product_in.formatted_price is not None:
        product.formatted_price = product_in.formatted_price
    if product_in.image is not None:
        product.image = product_in.image
    if product_in.in_stock is not None:
        product.in_stock = product_in.in_stock
    if product_in.rating is not None:
        product.rating = product_in.rating

    db.commit()
    db.refresh(product)
    return product
