from fastapi import APIRouter, HTTPException
from typing import List
from app.models.schemas import Item, ItemCreate, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])

items_db: List[Item] = []
item_id_counter = 1


@router.get("/", response_model=List[Item])
async def get_items():
    return items_db


@router.get("/{item_id}", response_model=Item)
async def get_item(item_id: int):
    for item in items_db:
        if item.id == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")


@router.post("/", response_model=Item)
async def create_item(item: ItemCreate):
    global item_id_counter
    new_item = Item(id=item_id_counter, **item.dict())
    items_db.append(new_item)
    item_id_counter += 1
    return new_item


@router.put("/{item_id}", response_model=Item)
async def update_item(item_id: int, item_update: ItemUpdate):
    for i, item in enumerate(items_db):
        if item.id == item_id:
            update_data = item_update.dict(exclude_unset=True)
            updated_item = item.copy(update=update_data)
            items_db[i] = updated_item
            return updated_item
    raise HTTPException(status_code=404, detail="Item not found")


@router.delete("/{item_id}")
async def delete_item(item_id: int):
    for i, item in enumerate(items_db):
        if item.id == item_id:
            items_db.pop(i)
            return {"message": "Item deleted successfully"}
    raise HTTPException(status_code=404, detail="Item not found")
