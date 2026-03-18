from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, HTTPException, Request, status
from app.models.todo import TodoCreate, TodoOut, TodoUpdate

# Todo routes (no authentication).
router = APIRouter()


def parse_object_id(todo_id: str) -> ObjectId:
    # Validate ObjectId early for consistent 400 errors.
    if not ObjectId.is_valid(todo_id):
        raise HTTPException(status_code=400, detail="Invalid todo id.")
    return ObjectId(todo_id)


def todo_from_doc(doc: dict) -> TodoOut:
    # Convert MongoDB's _id to a string id for API responses.
    doc["_id"] = str(doc["_id"])
    return TodoOut.model_validate(doc)


@router.post("/", response_model=TodoOut, status_code=status.HTTP_201_CREATED)
async def create_todo(payload: TodoCreate, request: Request) -> TodoOut:
    # Get the MongoDB collection from the app state.
    collection = request.app.state.todos_collection
    # Convert the incoming Pydantic model into a plain dict.
    document = payload.model_dump()
    # Always set created_at on the server side.
    document["created_at"] = datetime.now(timezone.utc)

    # Insert the new document and capture the inserted id.
    result = await collection.insert_one(document)
    document["_id"] = str(result.inserted_id)
    return TodoOut.model_validate(document)


@router.get("/", response_model=list[TodoOut])
async def list_todos(request: Request) -> list[TodoOut]:
    # Read all todos from the collection, newest first.
    collection = request.app.state.todos_collection
    cursor = collection.find({}).sort("created_at", -1)

    todos: list[TodoOut] = []
    # Iterate the async cursor and convert each doc to the response model.
    async for doc in cursor:
        todos.append(todo_from_doc(doc))

    return todos


@router.get("/{todo_id}", response_model=TodoOut)
async def get_todo(todo_id: str, request: Request) -> TodoOut:
    # Validate the id and look up the todo.
    collection = request.app.state.todos_collection
    oid = parse_object_id(todo_id)

    # Fetch the document by its ObjectId.
    doc = await collection.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="Todo not found.")

    return todo_from_doc(doc)


@router.put("/{todo_id}", response_model=TodoOut)
async def update_todo(
    todo_id: str, payload: TodoUpdate, request: Request
) -> TodoOut:
    # Validate the id and build the update payload.
    collection = request.app.state.todos_collection
    oid = parse_object_id(todo_id)
    update_doc = payload.model_dump(exclude_unset=True)

    if not update_doc:
        raise HTTPException(status_code=400, detail="No fields provided for update.")

    # Apply the update to the matching document.
    result = await collection.update_one({"_id": oid}, {"$set": update_doc})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Todo not found.")

    # Return the updated document.
    doc = await collection.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="Todo not found.")

    return todo_from_doc(doc)


@router.delete("/{todo_id}")
async def delete_todo(todo_id: str, request: Request) -> dict:
    # Validate the id and delete the document.
    collection = request.app.state.todos_collection
    oid = parse_object_id(todo_id)

    # Delete the document if it exists.
    result = await collection.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Todo not found.")

    return {"message": "Todo deleted."}
