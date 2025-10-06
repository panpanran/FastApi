from fastapi import APIRouter, Depends, status

from app.core.config import Settings, get_settings
from app.schemas.item import Item, ItemCreate, ItemOut

router = APIRouter(prefix="/items", tags=["items"])

DB: dict[str, Item] = {}

item_create_example = {
    "sku": "ABC_001",
    "name": "示例商品",
    "price": 12.50,
    "currency": "CNY",
    "quantity": 5,
    "tags": ["hot", "summer"],
}


@router.post(
    "",
    response_model=ItemOut,
    status_code=status.HTTP_201_CREATED,
    summary="创建商品",
    description="根据请求体创建一个商品，SKU 需满足正则约束，JPY 价格必须是整数。",
    responses={
        201: {"description": "创建成功"},
        422: {"description": "参数校验失败（Pydantic v2）"},
    },
)
def create_item(payload: ItemCreate, settings: Settings = Depends(get_settings)) -> ItemOut:
    item = Item(**payload.model_dump())
    DB[str(item.id)] = item
    return ItemOut(**item.model_dump())


@router.get(
    "",
    response_model=list[ItemOut],
    summary="商品列表",
    description="按创建时间倒序返回内存中的商品列表（示例环境）",
)
def list_items() -> list[ItemOut]:
    items = sorted(DB.values(), key=lambda x: x.created_at, reverse=True)
    return [ItemOut(**i.model_dump()) for i in items]
