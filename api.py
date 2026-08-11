from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

import utils

app = FastAPI(title="Users API", version="1.0.0")


class CreateUserRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    tags: list[str] = Field(default_factory=list)
    password: str | None = Field(default=None, min_length=1)


class StorePasswordRequest(BaseModel):
    password: str = Field(min_length=1)


class UserResponse(BaseModel):
    id: int
    name: str
    tags: list[str]


class CreateUserResponse(BaseModel):
    id: int


class ActiveUsersResponse(BaseModel):
    user_ids: list[int]


@app.on_event("startup")
def startup() -> None:
    utils.init_db()


@app.get("/")
def root() -> dict:
    return {
        "name": "Users API",
        "version": "1.0.0",
        "endpoints": {
            "health": "GET /health",
            "create_user": "POST /users",
            "get_user": "GET /users/{name}",
            "set_password": "POST /users/{user_id}/password",
            "mark_active": "POST /users/{user_id}/active",
            "active_users": "GET /active-users",
            "docs": "GET /docs",
        },
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/users", response_model=CreateUserResponse, status_code=status.HTTP_201_CREATED)
def create_user(payload: CreateUserRequest) -> CreateUserResponse:
    try:
        user_id = utils.add_user(payload.name, payload.tags)
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"User '{payload.name}' already exists",
            ) from exc
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user",
        ) from exc

    if payload.password is not None:
        utils.store_password(user_id, payload.password)

    return CreateUserResponse(id=user_id)


@app.get("/users/{name}", response_model=UserResponse)
def get_user(name: str) -> UserResponse:
    user = utils.get_user_by_name(name)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User '{name}' not found",
        )
    return UserResponse(**user)


@app.post("/users/{user_id}/password", status_code=status.HTTP_204_NO_CONTENT)
def set_password(user_id: int, payload: StorePasswordRequest) -> None:
    utils.store_password(user_id, payload.password)


@app.post("/users/{user_id}/active", status_code=status.HTTP_204_NO_CONTENT)
def mark_active(user_id: int) -> None:
    utils.set_active(user_id)


@app.get("/active-users", response_model=ActiveUsersResponse)
def list_active_users() -> ActiveUsersResponse:
    return ActiveUsersResponse(user_ids=utils.get_active_users())
