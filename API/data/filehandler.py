import json
import os
from typing import Dict, Any

JSON_FILE_PATH = os.path.join(os.path.dirname(__file__), "data.json")


def load_json() -> Dict[str, Any]:
    if not os.path.exists(JSON_FILE_PATH):
        raise ValueError("The data.json file was not found.")

    try:
        with open(JSON_FILE_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format: {e}") from e
    except OSError as e:
        raise ValueError(f"The file could not be read: {e}") from e

    if not isinstance(data, dict):
        raise ValueError("The root element of the JSON file must be an object.")

    if "Users" not in data or "Baskets" not in data:
        raise ValueError("The JSON file must contain 'Users' and 'Baskets' keys.")

    if not isinstance(data["Users"], list) or not isinstance(data["Baskets"], list):
        raise ValueError("'Users' and 'Baskets' must be lists.")

    return data


def save_json(data: Dict[str, Any]) -> None:
    try:
        with open(JSON_FILE_PATH, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
    except OSError as e:
        raise ValueError(f"The file could not be written: {e}") from e


def add_user(user: Dict[str, Any]) -> None:
    data = load_json()

    user_id = user.get("id")
    if user_id is None:
        raise ValueError("The user must contain an 'id' field.")

    for existing_user in data["Users"]:
        if existing_user.get("id") == user_id:
            raise ValueError(f"User with id {user_id} already exists.")

    data["Users"].append(user)
    save_json(data)


def add_basket(basket: Dict[str, Any]) -> None:
    data = load_json()

    basket_id = basket.get("id")
    user_id = basket.get("user_id")

    if basket_id is None:
        raise ValueError("The basket must contain an 'id' field.")
    if user_id is None:
        raise ValueError("The basket must contain a 'user_id' field.")

    user_exists = any(user.get("id") == user_id for user in data["Users"])
    if not user_exists:
        raise ValueError(f"User with id {user_id} does not exist.")

    for existing_basket in data["Baskets"]:
        if existing_basket.get("id") == basket_id:
            raise ValueError(f"Basket with id {basket_id} already exists.")
        if existing_basket.get("user_id") == user_id:
            raise ValueError(f"User with id {user_id} already has a basket.")

    if "items" not in basket:
        basket["items"] = []

    if not isinstance(basket["items"], list):
        raise ValueError("The basket 'items' field must be a list.")

    data["Baskets"].append(basket)
    save_json(data)


def add_item_to_basket(user_id: int, item: Dict[str, Any]) -> None:
    data = load_json()

    user_exists = any(user.get("id") == user_id for user in data["Users"])
    if not user_exists:
        raise ValueError(f"User with id {user_id} does not exist.")

    item_id = item.get("item_id")
    if item_id is None:
        raise ValueError("The item must contain an 'item_id' field.")

    for basket in data["Baskets"]:
        if basket.get("user_id") == user_id:
            items = basket.get("items", [])
            if not isinstance(items, list):
                raise ValueError("The basket 'items' field must be a list.")

            if any(existing_item.get("item_id") == item_id for existing_item in items):
                raise ValueError(f"Item with id {item_id} already exists in the basket.")

            items.append(item)
            save_json(data)
            return

    raise ValueError(f"No basket was found for user id {user_id}.")