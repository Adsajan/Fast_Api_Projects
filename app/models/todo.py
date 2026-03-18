from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TodoBase(BaseModel):
    # Shared fields for create/read models.
    title: str = Field(..., min_length=1)
    description: str | None = None


class TodoCreate(TodoBase):
    # Request model for creating a todo.
    pass


class TodoUpdate(BaseModel):
    # All fields optional for partial updates.
    title: str | None = Field(None, min_length=1)
    description: str | None = None


class TodoOut(TodoBase):
    # Expose MongoDB _id as a string in API responses.
    id: str = Field(alias="_id", serialization_alias="_id")
    created_at: datetime

    # Allow population by field name or alias.
    model_config = ConfigDict(populate_by_name=True)
