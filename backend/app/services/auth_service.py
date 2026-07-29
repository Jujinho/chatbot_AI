import re
from datetime import timedelta

from fastapi import Response

from app.core.config import settings
from app.core.constants import UserRole
from app.errors.exceptions import ConflictError, UnauthorizedError, ValidationError
from app.models import User
from app.payload.request.user import UserCreate
from app.payload.response.shared import Message
from app.payload.response.user import UserPublic
from app.repositories import ProfileRepo, UserRepo
from app.security import (
    jwt_utils,
)
from app.security import (
    password as pwd_utils,
)
from app.security.schemas import Token, TokenPayload


class AuthService:
    def __init__(self, user_repo: UserRepo, profile_repo: ProfileRepo):
        self.user_repo = user_repo
        self.profile_repo = profile_repo
        self.algorithm = "HS256"
        self.cookie_name = settings.COOKIE_NAME

    def _verify_email(self, email: str) -> str:
        """
        Verify that the email is valid (rmit.edu.vn) and not already in use
        """
        if not re.match(r"^[a-zA-Z0-9._%+-]+@rmit\.edu\.vn$", email):
            raise ValidationError(
                "Invalid email. Please use your RMIT email", target="user.email"
            )
        if self.user_repo.find_by_email(email):
            raise ConflictError(
                "User with this email already exists", target="user.email"
            )
        # if not self.profile_repo.find_by_email(email):
        #     raise ConflictError(
        #         "User with this email does not have a profile", target="user.email"
        #     )
        return email

    def _verify_role(self, role: UserRole) -> UserRole:
        """
        Verify that the role is valid and return the role
        """
        if role != UserRole.STUDENT:
            raise ValidationError("Only students can register", target="user.role")
        return role

    def get_current_user(self, token: str) -> UserPublic:
        payload: TokenPayload = jwt_utils.decode_token(token, self.algorithm)
        user_data = payload.model_dump()
        print("user_data: ", user_data)
        return UserPublic.model_validate(user_data, update={"id": payload.sub})

    def authenticate_user(self, email: str, password: str) -> User:
        user = self.user_repo.find_by_email(email)
        if not user:
            raise UnauthorizedError(message="Invalid credentials")
        if not pwd_utils.verify_password(password, user.hashed_password):
            raise UnauthorizedError(message="Invalid credentials")
        if not user.is_active:
            raise UnauthorizedError(message="User is not active")
        return user

    def create_access_token(self, user: User) -> str:
        profile = self.profile_repo.find_by_email(user.email)
        # if user.role == UserRole.STUDENT and not profile:
        #     raise UnauthorizedError(message="User does not have a profile")
        email = profile.email if profile else user.email
        student_id = profile.student_id if profile else None
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        payload = TokenPayload(
            sub=str(user.id),
            email=email,
            student_id=student_id,
            role=user.role,
            chat_history_consent=user.chat_history_consent,
        )
        return jwt_utils.create_token(payload, expires_delta, self.algorithm)

    # Login: authenticate user, create token, and set cookie
    def login(self, response: Response, email: str, password: str) -> Message:
        user: User = self.authenticate_user(email, password)
        token = self.create_access_token(user)
        response.set_cookie(
            key=self.cookie_name,
            value=token,
            httponly=True,
            secure=settings.ENVIRONMENT == "production",
            max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )
        return Message(message="Login successful")

    def login_for_access_token(self, email: str, password: str) -> Token:
        user: User = self.authenticate_user(email, password)
        token = self.create_access_token(user)
        return Token(access_token=token, token_type="bearer")

    def logout(self, response: Response) -> Message:
        response.delete_cookie(self.cookie_name)
        return Message(message="Logout successful")

    def register(self, user: UserCreate) -> UserPublic:
        role = self._verify_role(user.role)
        email = self._verify_email(user.email)
        user.email = email
        user.role = role
        user_db: User = User.model_validate(
            obj=user,
            update={"hashed_password": pwd_utils.get_password_hash(user.password)},
        )
        user_db.created_by = user_db.id if user.created_by is None else user.created_by
        saved_user = self.user_repo.save(user_db)
        return UserPublic.model_validate(saved_user)
