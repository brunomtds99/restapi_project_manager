from database import Base, engine
from models import User, Project, Task

Base.metadata.create_all(engine)