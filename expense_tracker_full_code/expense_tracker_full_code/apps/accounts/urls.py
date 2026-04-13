from django.urls import path
from .views import register_view, login_view, verify_security_view, logout_view

urlpatterns = [
    path("register/", register_view, name="register"),
    path("login/", login_view, name="login"),
    path("verify-security/", verify_security_view, name="verify_security"),
    path("logout/", logout_view, name="logout"),
]
