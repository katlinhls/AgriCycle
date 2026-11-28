from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

from .models import Profile


class LoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"placeholder": "Email Address", "autocomplete": "email"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Password", "autocomplete": "current-password"})
    )
    remember = forms.BooleanField(required=False)


class RegisterForm(forms.Form):
    full_name = forms.CharField(
        max_length=150, widget=forms.TextInput(attrs={"placeholder": "Full Name"})
    )
    email = forms.EmailField(widget=forms.EmailInput(attrs={"placeholder": "Email Address"}))
    contact_number = forms.CharField(
        max_length=20, widget=forms.TextInput(attrs={"placeholder": "Contact Number"})
    )
    address = forms.CharField(
        max_length=255, widget=forms.TextInput(attrs={"placeholder": "Address / Barangay"})
    )
    account_type = forms.ChoiceField(
        choices=[("", "Account Type")] + Profile.ACCOUNT_TYPES
    )
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Password"}))
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Confirm Password"})
    )

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        cleaned = super().clean()
        pw, confirm = cleaned.get("password"), cleaned.get("confirm_password")
        if pw and confirm and pw != confirm:
            self.add_error("confirm_password", "Passwords do not match.")
        if pw:
            try:
                validate_password(pw)
            except forms.ValidationError as e:
                self.add_error("password", e)
        return cleaned

    def save(self):
        d = self.cleaned_data
        first, _, last = d["full_name"].strip().partition(" ")
        user = User.objects.create_user(
            username=d["email"],
            email=d["email"],
            password=d["password"],
            first_name=first,
            last_name=last,
        )
        Profile.objects.create(
            user=user,
            contact_number=d["contact_number"],
            address=d["address"],
            account_type=d["account_type"],
        )
        return user
