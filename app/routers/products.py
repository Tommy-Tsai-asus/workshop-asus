from typing import Annotated, Callable, Literal

from fastapi import APIRouter, HTTPException, Query, status

from app.models import Product, ProductPage
from app.repository import get_product, list_products

router = APIRouter(prefix="/products", tags=["products"])

_SORT_KEYS: dict[str, Callable[[Product], object]] = {
    "name": lambda p: p.name,
    "price": lambda p: p.price,
}


@router.get("", response_model=ProductPage)
def read_products(
    q: Annotated[str | None, Query(max_length=100)] = None,
    sort: Annotated[Literal["name", "price"] | None, Query()] = None,
    order: Annotated[Literal["asc", "desc"], Query()] = "asc",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=20)] = 20,
) -> ProductPage:
    products: list[Product] = list_products()

    if q is not None:
        q_lower = q.lower()
        products = [
            p for p in products if q_lower in p.name.lower() or q_lower in p.category.lower()
        ]

    if sort is not None:
        products = sorted(products, key=_SORT_KEYS[sort], reverse=(order == "desc"))

    total = len(products)
    start = (page - 1) * page_size
    items = products[start : start + page_size]

    return ProductPage(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{product_id}", response_model=Product)
def read_product(product_id: int) -> Product:
    product = get_product(product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return product
