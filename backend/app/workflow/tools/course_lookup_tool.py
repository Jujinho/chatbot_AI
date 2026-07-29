from langchain_core.tools import tool
from pydantic import BaseModel
from sqlmodel import Session

from app.core.db import engine
from app.repositories.course_repo import CourseRepo
from app.workflow.retrievers import get_course_retriever


class CourseLookup(BaseModel):
    query: str | None = None
    course_codes: list[str] = []


@tool(
    "course_lookup",
    description="Lookup courses based on the query",
    args_schema=CourseLookup,
)
def course_lookup_tool(
    query: str | None = None, course_codes: list[str] = None
) -> list[str]:
    """Lookup courses based on the query"""
    course_docs = []
    if course_codes and len(course_codes) > 0:
        with Session(engine) as session:
            course_repo = CourseRepo(session)
            for course_code in course_codes:
                course = course_repo.find_by_code(course_code)
                if course:
                    course_docs.append(
                        course.model_dump(
                            include={
                                "code",
                                "name",
                                "description",
                                "objectives",
                                "credits",
                                "semesters",
                            }
                        )
                    )

    if query:
        course_retriever = get_course_retriever()
        courses = course_retriever.invoke(query)
        course_docs.extend([course.page_content for course in courses])
    return course_docs
