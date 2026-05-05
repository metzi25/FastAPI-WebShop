# WebShop FastAPI REST API

## Overview
WebShop FastAPI REST API is a Python-based backend project that implements a simple webshop API for managing users, shopping bags, and basket items. The application exposes REST endpoints through FastAPI and stores all handled data in a local `data.json` file.

The API allows users to be added to the webshop, shopping bags to be assigned to users, and products to be placed into a user's shopping bag. Basket items can also be updated or deleted, and the total value of a user's basket can be queried based on product prices and quantities.

The project was created for a Python assignment focused on completing a FastAPI implementation with proper schemas, endpoint responses, JSON file handling, validation, and error handling.

## Main Features
- Add a new user to the webshop
- Create a shopping bag for an existing user
- Add an item to a user's shopping bag
- Update an existing item in a shopping bag
- Delete an item from a shopping bag
- Get one user's data by ID
- List all users
- Get all items from a user's shopping bag
- Calculate the total value of a user's shopping bag
- Save and reload JSON data files
- Validate request data with Pydantic models
- Return structured JSON responses with proper HTTP status codes

## Project Structure
```text
webshop-fastapi-api/
├── data/
│   ├── data.json
│   ├── default.json
│   ├── filehandler.py
│   └── filereader.py
├── routers/
│   └── routes.py
├── schemas/
│   └── schema.py
├── main.py
└── README.md
```

## Technologies Used
- **Python** – the core programming language of the application
- **FastAPI** – web framework used to create the REST API endpoints
- **Uvicorn** – ASGI server used to run the FastAPI application locally
- **Pydantic** – data validation and schema definition
- **JSON** – file-based data storage for users, baskets, and items

## Architecture Summary
The application follows a small modular backend structure:
- **API layer**: `main.py` creates the FastAPI application and includes the router
- **Router layer**: `routers/routes.py` defines the REST endpoints and HTTP error handling
- **Schema layer**: `schemas/schema.py` defines the `User`, `Basket`, and `Item` Pydantic models
- **Data reader layer**: `data/filereader.py` reads and queries data from `data.json`
- **Data writer layer**: `data/filehandler.py` validates write operations and saves changes to `data.json`
- **Data storage layer**: `data/data.json` stores the current webshop data, while `data/default.json` can be used as a backup/default dataset

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Returns the shop welcome message |
| `POST` | `/adduser` | Adds a new user to the webshop |
| `POST` | `/addshoppingbag` | Creates a shopping bag for a user |
| `POST` | `/additem` | Adds an item to a user's shopping bag |
| `PUT` | `/updateitem` | Updates an item in a user's shopping bag |
| `DELETE` | `/deleteitem` | Deletes an item from a user's shopping bag |
| `GET` | `/user` | Returns one user's data by user ID |
| `GET` | `/users` | Returns all users |
| `GET` | `/shoppingbag` | Returns all items in a user's shopping bag |
| `GET` | `/getusertotal` | Returns the total value of a user's shopping bag |
| `POST` | `/save` | Copies a source JSON file to a destination file |
| `POST` | `/reload` | Reloads saved JSON data into a destination file |

## Data Models

### User
```json
{
  "id": 1,
  "name": "Banános Joe",
  "email": "bjoe@redneckcity.com"
}
```

### Item
```json
{
  "item_id": 201,
  "name": "Alma",
  "brand": "Jonatán",
  "price": 9.99,
  "quantity": 2
}
```

### Basket
```json
{
  "id": 101,
  "user_id": 1,
  "items": [
    {
      "item_id": 201,
      "name": "Alma",
      "brand": "Jonatán",
      "price": 9.99,
      "quantity": 2
    }
  ]
}
```

## Validation Rules
- Numeric ID fields must be greater than or equal to `0`
- Item `price` must be greater than or equal to `0`
- Item `quantity` must be greater than or equal to `0`
- User `email` must be a valid email address
- User `name` cannot be empty
- Item `name` and `brand` cannot be empty
- A user ID must be unique
- A basket ID must be unique
- A user can only have one shopping bag
- An item ID must be unique inside the same user's shopping bag

## Build & Run
I used a local Python environment during development, but the application can also be run from the terminal.

Install the required packages:
```bash
pip install fastapi uvicorn pydantic email-validator
```

Run the API:
```bash
uvicorn main:app --reload --port 9000
```

The running application is available at:
```text
http://127.0.0.1:9000
```

The automatically generated Swagger UI is available at:
```text
http://127.0.0.1:9000/docs
```

The ReDoc documentation is available at:
```text
http://127.0.0.1:9000/redoc
```

## Example Requests

### Add a new user
```http
POST /adduser
```

Request body:
```json
{
  "id": 13,
  "name": "New User",
  "email": "new.user@example.com"
}
```

### Create a shopping bag for a user
```http
POST /addshoppingbag?userid=13
```

### Add an item to a user's shopping bag
```http
POST /additem?userid=13
```

Request body:
```json
{
  "item_id": 301,
  "name": "Apple",
  "brand": "Jonatan",
  "price": 9.99,
  "quantity": 2
}
```

### Update an item
```http
PUT /updateitem?userid=13&itemid=301
```

Request body:
```json
{
  "item_id": 301,
  "name": "Apple",
  "brand": "Jonatan",
  "price": 10.99,
  "quantity": 3
}
```

### Delete an item
```http
DELETE /deleteitem?userid=13&itemid=301
```

### Get a user's basket total
```http
GET /getusertotal?userid=13
```

## Testing
The API can be tested through the built-in Swagger UI at `/docs`. External API testing tools such as Postman can also be used to check all endpoints, request bodies, response bodies, validation errors, and HTTP status codes.

## Notes
- The project uses a local JSON file instead of a relational database.
- `data.json` contains the active dataset used by the API.
- `default.json` can be used as a backup dataset for restoring data.
- The root endpoint returns the configured shop name: `WebShop`.
- The application includes validation and error handling for invalid JSON structure, missing users, missing baskets, duplicate IDs, and invalid request data.
