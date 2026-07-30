from dotenv import load_dotenv
import os

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas import (
    UserCreate,
    UserResponse, 
    LoginRequest, 
    TokenResponse, 
    ProjectResponse, 
    ProjectCreate, 
    ProjectListResponse, 
    TaskCreate, 
    TaskResponse, 
    UserUpdate, 
    ProjectUpdate,
    TaskUpdate,
    TaskUpdateStatus
)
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

# -------------- USUÁRIOS --------------

@app.post('/users', response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    new_user = User(**user.model_dump(), profile_type = UserType.COMMON)
    new_user.password = hash_pass(new_user.password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.get('/users', response_model=list[UserResponse])
def show_all_users(user: User = Depends(get_current_user), db: Session = Depends(get_db)):

    all_users = db.query(User).all()

    return all_users

@app.get('/users/{user_id}', response_model=UserResponse)
def show_user(user_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):

    find_user = db.query(User).filter(User.id == user_id).first()

    if not find_user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado!")

    return find_user

@app.patch('/users/{user_id}', response_model=UserResponse)
def update_user(user_id:int, updates: UserUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.profile_type != UserType.ADMIN and user.id != user_id:
        raise HTTPException(status_code=403, detail="Você não tem permissão para alterar este usuário")
    find_user = db.query(User).filter(User.id == user_id).first()
    if not find_user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    update_dict = updates.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(find_user, field, value)
    db.commit()
    db.refresh(find_user)
    return find_user

@app.delete('/users/{user_id}', status_code=204)
def delete_user(user_id:int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.profile_type != UserType.ADMIN and user.id != user_id:
        raise HTTPException(status_code=403, detail="Você não tem permissão para excluir usuários")

    user_to_delete = db.query(User).filter(User.id == user_id).first()

    if not user_to_delete:
        raise HTTPException(status_code=404, detail="Usuário não encontrado!")

    if user_to_delete.owned_projects != []:
        raise HTTPException(status_code=409, detail="O usuário é dono de um ou mais projetos, impossível deletar.")
    else:
        user_to_delete.teams = []
        user_to_delete.assigned_tasks = []
        db.delete(user_to_delete)
        db.commit()

# -------------- PROJETOS --------------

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

@app.patch('/projects/{project_id}', response_model=ProjectResponse)
def update_project(project_id: int, updates: ProjectUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail='Projeto não encontrado. Verifique o id')
    if project.owner != user:
        raise HTTPException(status_code=403, detail='Apenas o dono do projeto pode fazer alterações')
    update_dict = updates.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project

@app.delete('/projects/{project_id}', status_code=204)
def delete_project(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project_to_del = db.query(Project).filter(Project.id == project_id).first()

    if not project_to_del:
        raise HTTPException(status_code=404, detail="O projeto buscado não foi encontrado!")

    if user != project_to_del.owner:
        raise HTTPException(status_code=403, detail="Você não tem permissão para excluir este projeto!")

    db.delete(project_to_del)
    db.commit()

# -------------- TASKS --------------

@app.post('/projects/{project_id}/tasks',response_model=TaskResponse)
def create_task(project_id: int, task: TaskCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="o id do projeto não existe, verifique e tente novamente")

    if user != project.owner:
        raise HTTPException(status_code=403, detail="Você não tem permissão para criar tasks nesse projeto")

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

@app.get('/projects/{project_id}/tasks',response_model=list[TaskResponse])
def get_project_task(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="o id do projeto não existe, verifique e tente novamente")

    if user not in project.team and user != project.owner:
        raise HTTPException(status_code=403, detail="Você não é parte do time deste projeto")

    return project.tasks

@app.get('/me/tasks', response_model=list[TaskResponse])
def get_my_tasks(user: User = Depends(get_current_user)):
    return user.assigned_tasks

@app.patch('/projects/{project_id}/tasks/{task_id}', response_model=TaskResponse)
def update_task(project_id: int, task_id: int, updates: TaskUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404,detail='O projeto que você informou não foi encontrasdo')

    task = db.query(Task).filter(Task.id == task_id, Task.project_id == project_id).first()

    if not task:
        raise HTTPException(status_code=404,detail='A task que você procura não foi encontrada ou não pertence ao projeto informado')

    if user != project.owner:
        raise HTTPException(status_code=403, detail='Você não tem permissão para fazer alteração nessa task. Contate o dono do projeto')

    update_dict = updates.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task

@app.patch('/projects/{project_id}/tasks/{task_id}/status', response_model=TaskResponse)
def update_task_status(project_id: int, task_id: int, updates: TaskUpdateStatus, user: User = Depends(get_current_user), db: Session = Depends(get_db)):

    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404,detail='O projeto que você informou não foi encontrasdo')

    task = db.query(Task).filter(Task.id == task_id, Task.project_id == project_id).first()

    if not task:
        raise HTTPException(status_code=404,detail='A task que você procura não foi encontrada ou não pertence ao projeto informado')

    if user not in task.assignees:
        raise HTTPException(status_code=403, detail='Você não faz parte dos responsáveis por essa task')

    task.status = updates.status
    db.commit()
    db.refresh(task)
    return task

@app.delete('/projects/{project_id}/tasks/{task_id}', status_code=204)
def delete_task(project_id: int, task_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404,detail='O projeto que você informou não foi encontrasdo')

    task_to_delete = db.query(Task).filter(Task.id == task_id, Task.project_id == project_id).first()

    if not task_to_delete:
        raise HTTPException(status_code=404,detail='A task que você procura não foi encontrada ou não pertence ao projeto informado')

    if user != project.owner:
        raise HTTPException(status_code=403, detail='Você não tem permissão para excluir essa task. Contate o dono do projeto')

    db.delete(task_to_delete)
    db.commit()