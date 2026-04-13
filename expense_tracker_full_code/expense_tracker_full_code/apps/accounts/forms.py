from django import forms
from django.contrib.auth import authenticate
from .models import User, SECURITY_QUESTIONS

INPUT_ATTRS = {"autocomplete": "off"}

class RegisterForm(forms.Form):
    name = forms.CharField(
        max_length=120,
        widget=forms.TextInput(attrs={"placeholder":"Your full name", **INPUT_ATTRS}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"placeholder":"name@example.com", "autocomplete":"email"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder":"Create a strong password (min 8 chars)", "autocomplete":"new-password", "id":"id_password"}),
        min_length=8,
    )
    security_question = forms.ChoiceField(choices=SECURITY_QUESTIONS)
    security_answer = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder":"Your answer (case-insensitive)", "autocomplete":"new-password", "id":"id_security_answer"})
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already registered")
        return email

    def save(self):
        return User.objects.create_user(
            email=self.cleaned_data["email"],
            name=self.cleaned_data["name"].strip(),
            password=self.cleaned_data["password"],
            security_question=self.cleaned_data["security_question"],
            security_answer=self.cleaned_data["security_answer"],
        )

class LoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"placeholder":"name@example.com", "autocomplete":"email"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder":"Your password", "autocomplete":"current-password", "id":"id_password"})
    )

    def clean(self):
        cleaned = super().clean()
        email = (cleaned.get("email") or "").strip().lower()
        password = cleaned.get("password")
        user = authenticate(email=email, password=password)
        if not user:
            raise forms.ValidationError("Invalid email or password")
        cleaned["user"] = user
        return cleaned

class SecurityVerifyForm(forms.Form):
    security_answer = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder":"Enter your security answer", "autocomplete":"one-time-code", "id":"id_security_answer"})
    )

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user")
        super().__init__(*args, **kwargs)

    def clean_security_answer(self):
        ans = self.cleaned_data["security_answer"]
        if not self.user.verify_security_answer(ans):
            raise forms.ValidationError("Incorrect security answer")
        return ans
