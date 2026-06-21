import hashlib
from datetime import datetime
from models import SessionLocal, User


class UserService:
    def __init__(self):
        self.db = SessionLocal()

    def _hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def register(self, username: str, password: str, email: str = None) -> bool:
        if self.db.query(User).filter(User.username == username).first():
            return False
        user = User(
            username=username,
            password_hash=self._hash_password(password),
            email=email
        )
        self.db.add(user)
        self.db.commit()
        return True

    def login(self, username: str, password: str) -> User | None:
        user = self.db.query(User).filter(User.username == username).first()
        if user and user.password_hash == self._hash_password(password):
            user.last_login = datetime.now()
            self.db.commit()
            self.db.refresh(user)
            _ = user.id, user.username, user.email, user.is_active
            return user
        return None

    def get_current_user(self) -> User | None:
        user = self.db.query(User).filter(User.is_active == True).first()
        if user:
            _ = user.id, user.username
        return user

    def get_user_by_id(self, user_id: int) -> User | None:
        user = self.db.query(User).filter(User.id == user_id).first()
        if user:
            _ = user.id, user.username, user.email
        return user

    def close(self):
        self.db.close()
