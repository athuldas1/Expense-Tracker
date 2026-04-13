from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods

from .forms import RegisterForm, LoginForm, SecurityVerifyForm

@require_http_methods(["GET", "POST"])
def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Registration successful. Please login.")
        return redirect("login")
    return render(request, "accounts/register.html", {"form": form})

@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.cleaned_data["user"]
        request.session["preauth_user_id"] = user.id
        messages.info(request, "Password verified. Please answer your security question.")
        return redirect("verify_security")
    return render(request, "accounts/login.html", {"form": form})

@require_http_methods(["GET", "POST"])
def verify_security_view(request):
    user_id = request.session.get("preauth_user_id")
    if not user_id:
        return redirect("login")

    from .models import User
    user = User.objects.filter(id=user_id, is_active=True).first()
    if not user:
        request.session.pop("preauth_user_id", None)
        return redirect("login")

    form = SecurityVerifyForm(request.POST or None, user=user)
    if request.method == "POST" and form.is_valid():
        request.session.pop("preauth_user_id", None)
        login(request, user)
        messages.success(request, "Login successful.")
        return redirect("dashboard")

    return render(request, "accounts/verify_security.html", {"form": form, "question": user.get_security_question_display()})

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Logged out.")
    return redirect("login")
