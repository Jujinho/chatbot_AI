import logging

from sqlmodel import Session

from app.core.db import engine, init_db, seed_courses, seed_enrollments, seed_profiles

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init() -> None:
    with Session(engine) as session:
        try:
            init_db(session)
            seed_courses(session)
            seed_profiles(session)
            seed_enrollments(session)
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            session.rollback()
            raise e


def main() -> None:
    logger.info("Creating initial data")
    init()
    logger.info("Initial data created")


if __name__ == "__main__":
    main()
