from sqlmodel import SQLModel, create_engine, Session

from app.core.config import DATABASE_URL, DB_AUTO_CREATE

connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)


def init_db():
    if DB_AUTO_CREATE:
        SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session

