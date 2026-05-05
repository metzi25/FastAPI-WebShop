import json
import os
from typing import Dict, Any, List

JSON_FILE_PATH = os.path.join(os.path.dirname(__file__), "data.json")


def load_json() -> Dict[str, Any]:
    if not os.path.exists(JSON_FILE_PATH):
        raise ValueError("The JSON file does not exist.")

    try:
        with open(JSON_FILE_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format: {e}") from e
    except OSError as e:
        raise ValueError(f"The file is not readable: {e}") from e

    if not isinstance(data, dict):
        raise ValueError("The root element of the JSON must be an object.")

    if "Users" not in data or "Baskets" not in data:
        raise ValueError("The JSON file must contain 'Users' and 'Baskets' keys.")

    if not isinstance(data["Users"], list) or not isinstance(data["Baskets"], list):
        raise ValueError("The 'Users' and 'Baskets' fields must be lists.")

    return data


def get_user_by_id(user_id: int) -> Dict[str, Any]:
    data = load_json()

    for user in data["Users"]:
        if user.get("id") == user_id:
            return user

    raise ValueError(f"The user with ID {user_id} does not exist.")


def get_basket_by_user_id(user_id: int) -> List[Dict[str, Any]]:
    data = load_json()

    for basket in data["Baskets"]:
        if basket.get("user_id") == user_id:
            items = basket.get("items", [])
            if not isinstance(items, list):
                raise ValueError("The 'items' field of the basket must be a list.")
            return items

    raise ValueError(f"The basket for user with ID {user_id} does not exist.")


def get_all_users() -> List[Dict[str, Any]]:
    data = load_json()
    return data["Users"]


def get_total_price_of_basket(user_id: int) -> float:
    items = get_basket_by_user_id(user_id)

    total = 0.0
    for item in items:
        price = item.get("price")
        quantity = item.get("quantity")

        if price is None or quantity is None:
            raise ValueError("The 'price' or 'quantity' field is missing from the item.")

        if price < 0 or quantity < 0:
            raise ValueError("The 'price' and 'quantity' values cannot be negative.")

        total += price * quantity

    return total