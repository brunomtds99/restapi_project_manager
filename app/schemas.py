from pydantic import BaseModel
from app.models import UserType, StatusEnum
from datetime import datetime


class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class UserCreate(BaseModel):
    name: str
    username: str
    email: str
    password: str
    position: str

class UserResponse(BaseModel):
    id: int
    name: str
    username: str
    email: str
    position: str
    profile_type: UserType

    class Config:
        from_attributes = True

class ProjectCreate(BaseModel):
    name: str
    description: str
    deadline: datetime
    team_ids: list[int]

class ProjectResponse(BaseModel):
    id: int
    owner_id: int
    name: str
    description: str
    deadline: datetime
    status: StatusEnum

    class Config:
        from_attributes = True

class ProjectListResponse(BaseModel):
    owned_projects: list[ProjectResponse]
    assigned_projects: list[ProjectResponse]
    all_projects: list[ProjectResponse]

class TaskCreate(BaseModel):
    name: str
    description: str
    deadline: datetime
    assignees_id: list[int]

class TaskResponse(BaseModel):
    id: int
    name: str
    description: str
    status: StatusEnum
    deadline: datetime
    assignees_id: list[int]
    project_id: int

    class Config:
        from_attributes = True
