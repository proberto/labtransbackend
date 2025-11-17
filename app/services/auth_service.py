from sqlalchemy.orm import Session
from app.models.user import User
from app import auth


class AuthService:
    @staticmethod
    def get_user_by_username(db: Session, username: str) -> User:
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> User:
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def create_user(
        db: Session,
        username: str,
        email: str,
        hashed_password: str,
        full_name: str = None
    ) -> User:
        db_user = User(
            username=username,
            email=email,
            full_name=full_name,
            hashed_password=hashed_password
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def authenticate_user(db: Session, username_or_email: str, password: str) -> User:
        """
        Autentica usuário por username ou email.
        """
        return auth.authenticate_user(db, username_or_email, password)

