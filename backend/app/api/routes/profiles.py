from fastapi import APIRouter, HTTPException
from sqlmodel import Field, SQLModel

from app.api.deps import (
    CourseRepoDep,
    CurrentUserDep,
    EnrollmentRepoDep,
    ProfileRepoDep,
)
from app.models import Profile

router = APIRouter()


class ProfileCreate(SQLModel):
    name: str
    email: str
    student_id: str | None = Field(default=None)
    bio: str | None = Field(default=None)
    psychometric_result: str | None = Field(default=None)


class ProfileUpdate(SQLModel):
    student_id: str | None = Field(default=None)
    bio: str | None = Field(default=None)
    psychometric_result: str | None = Field(default=None)


@router.get("/me")
def get_current_profile(current_user: CurrentUserDep, profile_repo: ProfileRepoDep):
    profile = profile_repo.find_by_email(current_user.email)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.put("/me")
def update_current_profile(
    current_user: CurrentUserDep,
    profile_repo: ProfileRepoDep,
    profile_update: ProfileUpdate,
):
    profile = profile_repo.find_by_email(current_user.email)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    updated_profile = profile.sqlmodel_update(
        profile_update.model_dump(exclude_unset=True, exclude_none=True)
    )
    profile_repo.save(updated_profile)
    return profile


@router.post("/me")
def create_current_profile(current_user: CurrentUserDep, profile_repo: ProfileRepoDep):
    profile = profile_repo.find_by_email(current_user.email)
    if profile:
        raise HTTPException(status_code=400, detail="Profile already exists")
    profile_create = ProfileCreate(
        name=current_user.name,
        email=current_user.email,
        student_id=current_user.student_id if current_user.student_id else None,
        bio=None,
        psychometric_result=None,
        updated_by=str(current_user.id),
    )
    profile = Profile.model_validate(profile_create)
    profile_repo.save(profile)
    return profile


@router.get("/me/enrollments")
def get_current_enrollments(
    current_user: CurrentUserDep,
    enrollment_repo: EnrollmentRepoDep,
    course_repo: CourseRepoDep,
):
    enrollments = enrollment_repo.find_by_student_id(current_user.student_id)
    results = []
    for enrollment in enrollments:
        course = course_repo.find_by_code(enrollment.course_code)
        results.append(
            enrollment.model_dump(include={"status", "enrolled_semester"})
            | course.model_dump(include={"code", "name"})
        )
    return results
