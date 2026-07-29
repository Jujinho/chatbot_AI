from langchain_core.runnables.config import RunnableConfig
from langchain_core.tools import tool
from sqlmodel import Session

from app.core.db import engine
from app.models.profile import Profile
from app.repositories import CourseRepo, EnrollmentRepo, ProfileRepo


@tool("get_profile", description="Get the user's profile")
def get_profile_tool(config: RunnableConfig) -> Profile | None:
    """Get the user's profile"""
    student_id = config.get("configurable").get("student_id")
    if not student_id:
        return None
    with Session(engine) as session:
        profile_repo = ProfileRepo(session)
        profile = profile_repo.find_by_student_id(student_id)
        return profile.model_dump_json()


@tool("get_enrollment", description="Get the user's enrollment")
def get_enrollment_tool(config: RunnableConfig) -> list[dict]:
    """Get the user's enrollment"""
    student_id = config.get("configurable").get("student_id")
    if not student_id:
        return []
    with Session(engine) as session:
        enrollment_repo = EnrollmentRepo(session)
        course_repo = CourseRepo(session)
        enrollments = enrollment_repo.find_by_student_id(student_id)
        results = []
        for enrollment in enrollments:
            course_db = course_repo.find_by_code(enrollment.course_code)
            course = course_db.model_dump(
                include={"code", "name", "description", "objectives", "credits"}
            )
            result = {
                **enrollment.model_dump(include={"status", "enrolled_semester"}),
                **course,
            }
            results.append(result)
    return results


def update_profile_tool(
    bio: str | None, psychometric_result: str | None, config: RunnableConfig
) -> bool:
    """Update the user's profile"""
    student_id = config.get("configurable").get("student_id")
    if not student_id:
        return False
    with Session(engine) as session:
        profile_repo = ProfileRepo(session)
        profile = profile_repo.find_by_student_id(student_id)
        if not profile:
            return False
        profile.bio = bio if bio else None
        profile.psychometric_result = (
            psychometric_result if psychometric_result else None
        )
        profile_repo.save(profile)
        return True
    return False
