import os
import shutil

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from schemas.schema import User, Basket, Item
from data.filehandler import add_user, add_basket, add_item_to_basket, save_json
from data.filereader import (
    get_user_by_id,
    get_basket_by_user_id,
    get_all_users,
    get_total_price_of_basket,
    load_json
)

routers = APIRouter()


def _get_data_dir() -> str:
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(project_root, "data")


@routers.post('/adduser', response_model=User)
def adduser(user: User) -> User:
    try:
        add_user(user.model_dump())
        return JSONResponse(status_code=200, content=user.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@routers.post('/addshoppingbag')
def addshoppingbag(userid: int) -> str:
    try:
        get_user_by_id(userid)
        data = load_json()

        basket_ids = [basket.get("id", 0) for basket in data["Baskets"]]
        next_basket_id = max(basket_ids, default=0) + 1

        new_basket = {
            "id": next_basket_id,
            "user_id": userid,
            "items": []
        }

        add_basket(new_basket)
        return JSONResponse(status_code=200, content="Shopping bag was successfully added.")
    except ValueError as e:
        message = str(e)
        if "does not exist" in message:
            raise HTTPException(status_code=404, detail=message)
        raise HTTPException(status_code=400, detail=message)


@routers.post('/additem', response_model=Basket)
def additem(userid: int, item: Item) -> Basket:
    try:
        add_item_to_basket(userid, item.model_dump())

        data = load_json()
        for basket in data["Baskets"]:
            if basket.get("user_id") == userid:
                return JSONResponse(status_code=200, content=basket)

        raise HTTPException(status_code=404, detail="Basket not found.")
    except ValueError as e:
        message = str(e)
        if "does not exist" in message or "No basket was found" in message:
            raise HTTPException(status_code=404, detail=message)
        raise HTTPException(status_code=400, detail=message)


@routers.put('/updateitem', response_model=Basket)
def updateitem(userid: int, itemid: int, updateItem: Item) -> Basket:
    try:
        data = load_json()

        user_exists = any(user.get("id") == userid for user in data["Users"])
        if not user_exists:
            raise HTTPException(status_code=404, detail=f"User with id {userid} was not found.")

        for basket in data["Baskets"]:
            if basket.get("user_id") == userid:
                items = basket.get("items", [])

                target_index = None
                for index, existing_item in enumerate(items):
                    if existing_item.get("item_id") == itemid:
                        target_index = index
                        break

                if target_index is None:
                    raise HTTPException(status_code=404, detail=f"Item with id {itemid} was not found.")

                for index, existing_item in enumerate(items):
                    if index != target_index and existing_item.get("item_id") == updateItem.item_id:
                        raise HTTPException(
                            status_code=400,
                            detail=f"Item with id {updateItem.item_id} already exists in the basket."
                        )

                items[target_index] = updateItem.model_dump()
                save_json(data)
                return JSONResponse(status_code=200, content=basket)

        raise HTTPException(status_code=404, detail=f"No basket was found for user id {userid}.")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@routers.delete('/deleteitem', response_model=Basket)
def deleteitem(userid: int, itemid: int) -> Basket:
    try:
        data = load_json()

        user_exists = any(user.get("id") == userid for user in data["Users"])
        if not user_exists:
            raise HTTPException(status_code=404, detail=f"User with id {userid} was not found.")

        for basket in data["Baskets"]:
            if basket.get("user_id") == userid:
                items = basket.get("items", [])

                for index, existing_item in enumerate(items):
                    if existing_item.get("item_id") == itemid:
                        del items[index]
                        save_json(data)
                        return JSONResponse(status_code=200, content=basket)

                raise HTTPException(status_code=404, detail=f"Item with id {itemid} was not found.")

        raise HTTPException(status_code=404, detail=f"No basket was found for user id {userid}.")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@routers.get('/user', response_model=User)
def user(userid: int) -> User:
    try:
        found_user = get_user_by_id(userid)
        return JSONResponse(status_code=200, content=found_user)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@routers.get('/users', response_model=list[User])
def users() -> list[User]:
    try:
        all_users = get_all_users()
        return JSONResponse(status_code=200, content=all_users)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@routers.get('/shoppingbag', response_model=list[Item])
def shoppingbag(userid: int) -> list[Item]:
    try:
        items = get_basket_by_user_id(userid)
        return JSONResponse(status_code=200, content=items)
    except ValueError as e:
        message = str(e)
        if "does not exist" in message:
            raise HTTPException(status_code=404, detail=message)
        raise HTTPException(status_code=400, detail=message)


@routers.get('/getusertotal', response_model=float)
def getusertotal(userid: int) -> float:
    try:
        total = get_total_price_of_basket(userid)
        return JSONResponse(status_code=200, content=total)
    except ValueError as e:
        message = str(e)
        if "does not exist" in message:
            raise HTTPException(status_code=404, detail=message)
        raise HTTPException(status_code=400, detail=message)


@routers.post('/save')
def save(source: str, dest: str):
    try:
        data_dir = _get_data_dir()
        source_path = os.path.join(data_dir, source)
        dest_path = os.path.join(data_dir, dest)

        if not os.path.exists(source_path):
            raise HTTPException(status_code=404, detail=f"Source file '{source}' was not found.")

        shutil.copyfile(source_path, dest_path)

        return JSONResponse(
            status_code=200,
            content={"message": f"File '{source}' was successfully copied to '{dest}'."}
        )
    except HTTPException:
        raise
    except OSError as e:
        raise HTTPException(status_code=400, detail=f"File copy failed: {e}")


@routers.post('/reload')
def reload(dest: str, source: str):
    try:
        data_dir = _get_data_dir()
        source_path = os.path.join(data_dir, source)
        dest_path = os.path.join(data_dir, dest)

        if not os.path.exists(source_path):
            raise HTTPException(status_code=404, detail=f"Source file '{source}' was not found.")

        shutil.copyfile(source_path, dest_path)

        return JSONResponse(
            status_code=200,
            content={"message": f"File '{source}' was successfully reloaded into '{dest}'."}
        )
    except HTTPException:
        raise
    except OSError as e:
        raise HTTPException(status_code=400, detail=f"File reload failed: {e}")