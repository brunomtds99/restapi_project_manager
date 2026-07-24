from dotenv import load_dotenv
import os

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas import UserCreate, UserResponse, LoginRequest, TokenResponse, ProjectResponse, ProjectCreate, ProjectListResponse, TaskCreate, TaskResponse
from app.models import User, UserType, Project, StatusEnum, Task
from app.database import get_db
import bcrypt
import jwt
from datetime import datetime, timedelta, UTC
from fastapi.security import HTTPBearer

security = HTTPBearer()

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

app = FastAPI()

def criar_token(user_id: int):
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(UTC) + timedelta(hours=1)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return token

def get_current_user(credentials = Depends(security), db: Session = Depends(get_db)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload.get("sub")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token inválido")

    usuario = db.query(User).filter(User.id == int(user_id)).first()
    if not usuario:
        raise HTTPException(status_code=401, detail="Token inválido")

    return usuario

# Gerar hash

def hash_pass(password:str):
    senha_bytes = password.encode('utf-8')
    hash_gerado = bcrypt.hashpw(senha_bytes, bcrypt.gensalt())

    return hash_gerado.decode('utf-8')

@app.get('/me', response_model=UserResponse)
def read_current_user(usuario: User = Depends(get_current_user)):
    return usuario

@app.get('/')
def get_inicial():
    return {'Message': "Hello World!"}

@app.post('/login', response_model=TokenResponse)
def login(user: LoginRequest, db: Session = Depends(get_db)):
    usuario = db.query(User).filter(User.username == user.username).first()

    if not usuario:
        raise HTTPException(status_code=401, detail='Credenciais Inválidas')
    else:
        if bcrypt.checkpw(user.password.encode('utf-8'), usuario.password.encode('utf-8')):
            token = criar_token(usuario.id)
            return {"access_token": token, "token_type": "bearer"}
        else:
            raise HTTPException(status_code=401, detail='Credenciais Inválidas')


@app.post('/users', response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    new_user = User(**user.model_dump(), profile_type = UserType.COMMON)
    new_user.password = hash_pass(new_user.password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post('/projects', response_model=ProjectResponse)
def create_project(project: ProjectCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    new_project = Project(**project.model_dump(exclude={'team_ids'}), owner_id = user.id, status = StatusEnum.ONGOING)
    members = db.query(User).filter(User.id.in_(project.team_ids)).all()
    new_project.team = members
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project

@app.get('/projects', response_model=ProjectListResponse)
def read_all_projects(user: User = Depends(get_current_user), db: Session = Depends(get_db)):

    owned_projects = db.query(Project).filter(Project.owner_id == user.id).all()
    assigned_projects = user.teams

    if user.profile_type == UserType.ADMIN:
        all_projects = db.query(Project).all()
    else:
        all_projects = []

    return {
        "owned_projects": owned_projects,
        "assigned_projects": assigned_projects,
        "all_projects": all_projects,
    }

@app.post('/projects/{project_id}/tasks',response_model=TaskResponse)
def create_task(project_id: int, task: TaskCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="o id do projeto não existe, verifique e tente novamente")
    else:
        if user != project.owner:
            raise HTTPException(status_code=403, detail="Você não tem permissão para criar tasks nesse projeto")
        else:
            assignees = db.query(User).filter(User.id.in_(task.assignees_id)).all()

            all_in_project = all(assignee in project.team for assignee in assignees)

            if not all_in_project:
                raise HTTPException(status_code=400, detail='Algum usuário não pertence à equipe do projeto')
            else:
                new_task = Task(**task.model_dump(exclude={'assignees_id'}), status = StatusEnum.ONGOING, project_id = project_id)
                new_task.assignees = assignees
                db.add(new_task)
                db.commit()
                db.refresh(new_task)
                return new_task
