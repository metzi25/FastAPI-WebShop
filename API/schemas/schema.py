from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import List

ShopName = 'WebShop'


class Item(BaseModel):
    item_id: int = Field(ge=0)
    name: str
    brand: str
    price: float = Field(ge=0)
    quantity: int = Field(ge=0)

    @field_validator('name', 'brand')
    @classmethod
    def validate_text_fields(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError('Text fields cannot be empty.')
        return value.strip()


class Basket(BaseModel):
    id: int = Field(ge=0)
    user_id: int = Field(ge=0)
    items: List[Item]


class User(BaseModel):
    id: int = Field(ge=0)
    name: str
    email: EmailStr

    @field_validator('name')
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError('The name field cannot be empty.')
        return value.strip()