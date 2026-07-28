import enum
from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, String, Enum, ForeignKey, DateTime, Table

from app.database import Base


class UserType(enum.Enum):
    ADMIN = 'admin'
    COMMON = 'common'

class StatusEnum(enum.Enum):
    ONGOING = 'ongoing'
    DELAYED = 'delayed'
    FINISHED = 'finished'

project_users = Table(
    'project_users',
    Base.metadata,
    Column('project_id', Integer, ForeignKey('projects.id'), primary_key=True),
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
)

task_users = Table(
    'task_users',
    Base.metadata,
    Column('task_id', Integer, ForeignKey('tasks.id'), primary_key=True),
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True)
)

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    username = Column(String, nullable=False, unique=True)
    email = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    position = Column(String, nullable=False)
    profile_type = Column(Enum(UserType), nullable=False)
    

    owned_projects = relationship('Project', back_populates='owner')
    teams = relationship('Project', secondary=project_users, back_populates='team')
    assigned_tasks = relationship('Task', secondary=task_users, back_populates='assignees')

class Project(Base):
    __tablename__ = 'projects'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    status = Column(Enum(StatusEnum), nullable=False)
    owner_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    description = Column(String, nullable=False)
    deadline = Column(DateTime, nullable=False)

    owner = relationship('User', back_populates='owned_projects')
    team = relationship('User', secondary=project_users, back_populates='teams')
    tasks = relationship('Task', back_populates='project', cascade='all, delete-orphan')

class Task(Base):
    __tablename__ = 'tasks'

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    status = Column(Enum(StatusEnum), nullable=False)
    description = Column(String, nullable=False)
    deadline = Column(DateTime, nullable=False)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False)

    project = relationship('Project', back_populates='tasks')
    assignees = relationship('User', secondary=task_users, back_populates='assigned_tasks')

