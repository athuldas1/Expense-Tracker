from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.contrib.auth.hashers import make_password, check_password

SECURITY_QUESTIONS = [
    ("pet", "What is your first pet name?"),
    ("city", "Which city were you born in?"),
    ("school", "What is your school name?"),
    ("movie", "What is your favourite movie?"),
]

class UserManager(BaseUserManager):
    def create_user(self, email, name, password=None, security_question="pet", security_answer=None):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, security_question=security_question)
        user.set_password(password)
        if security_answer is None:
            raise ValueError("Security answer is required")
        user.security_answer_hash = make_password(security_answer.strip().lower())
        user.is_active = True
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password, security_question="pet", security_answer="admin"):
        user = self.create_user(
            email=email,
            name=name,
            password=password,
            security_question=security_question,
            security_answer=security_answer,
        )
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=120)
    security_question = models.CharField(max_length=20, choices=SECURITY_QUESTIONS, default="pet")
    security_answer_hash = models.CharField(max_length=255)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    def verify_security_answer(self, answer: str) -> bool:
        return check_password(answer.strip().lower(), self.security_answer_hash)

    def __str__(self):
        return self.email
