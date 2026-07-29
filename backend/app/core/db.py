import csv
import os
import uuid
from contextlib import contextmanager

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore
from sqlmodel import Session, SQLModel, create_engine, select

from app.core.config import settings
from app.core.constants import UserRole
from app.models import Course, Enrollment, Profile, User
from app.payload.request.user import UserCreate
from app.security import password

engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI))


@contextmanager
def get_checkpointer():
    with PostgresSaver.from_conn_string(
        str(settings.SQLALCHEMY_DATABASE_URI).replace(
            "postgresql+psycopg", "postgresql"
        )
    ) as saver:
        saver.setup()
        yield saver


@contextmanager
def get_store():
    with PostgresStore.from_conn_string(
        conn_string=str(settings.SQLALCHEMY_DATABASE_URI).replace(
            "postgresql+psycopg", "postgresql"
        ),
    ) as store:
        store.setup()
        yield store


def init_db(session: Session) -> None:
    """Initialize the database with the first superuser"""
    # Tables should be created with Alembic migrations for staging and production
    # But for local development, we create the tables manually
    if settings.ENVIRONMENT == "local":
        SQLModel.metadata.drop_all(engine)
        SQLModel.metadata.create_all(engine)
        with get_checkpointer() as checkpointer, get_store() as store:
            checkpointer.setup()
            store.setup()

    user: User | None = session.exec(
        select(User).where(User.email == settings.FIRST_SUPERUSER)
    ).first()

    if not user:
        user_in: UserCreate = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            role=UserRole.ADMIN,
        )
        try:
            user_out: User = User.model_validate(
                user_in,
                update={
                    "hashed_password": password.get_password_hash(user_in.password)
                },
            )
            session.add(user_out)
            session.commit()
            session.refresh(user_out)
            print(f"Created superuser: {user_out.email}")
        except Exception as e:
            print(f"Failed to create superuser: {e}")
            session.rollback()
            raise e
    else:
        print(f"Superuser already exists: {user.email}")


def seed_courses(session: Session) -> None:
    """Seed the courses"""
    file = "data/courses.csv"
    if not os.path.exists(file):
        print(f"File {file} does not exist")
        return
    with open(file) as file:
        reader = csv.DictReader(file)
        for row in reader:
            course = Course(
                id=uuid.uuid4(),
                code=row["code"],
                name=row["name"],
                description=row["description"],
                objectives=row["objectives"],
                credits=row["credits"],
                semesters=row["semesters"],
                created_by="DB",
            )
            session.add(course)
            session.commit()


def seed_profiles(session: Session) -> None:
    """Seed the profile"""
    file = "data/profiles.csv"
    if not os.path.exists(file):
        print(f"File {file} does not exist")
        return
    with open(file) as file:
        reader = csv.DictReader(file)
        for row in reader:
            # Seed profiles
            profile = Profile(
                id=uuid.uuid4(),
                student_id=row["student_id"],
                name=row["name"],
                email=row["email"],
                program=row["program"],
                created_by="DB",
            )
            session.add(profile)
            session.commit()


def seed_enrollments(session: Session) -> None:
    """Seed the enrollments"""
    file = "data/enrollments.csv"
    if not os.path.exists(file):
        print(f"File {file} does not exist")
        return
    with open(file) as file:
        reader = csv.DictReader(file)
        for row in reader:
            enrollment = Enrollment(
                id=uuid.uuid4(),
                student_id=row["student_id"],
                course_code=row["course_code"],
                status=row["status"],
                enrolled_semester=row["enrolled_semester"],
                created_by="DB",
            )
            session.add(enrollment)
            session.commit()
