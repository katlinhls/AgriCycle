from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import LoginForm, RegisterForm


# Register View
def register_user(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully! You can now log in.")
            return redirect("login_user")
        messages.error(request, "Please correct the errors below.")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


# Login View
def login_user(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data["email"].lower(),
                password=form.cleaned_data["password"],
            )
            if user is not None:
                login(request, user)
                if not form.cleaned_data["remember"]:
                    request.session.set_expiry(0)  # session ends when browser closes
                messages.success(request, f"Welcome back, {user.first_name or user.username}!")

                # If the user was sent here from a protected page, go back to it
                next_url = request.GET.get("next")
                if next_url and url_has_allowed_host_and_scheme(
                    next_url, allowed_hosts={request.get_host()}
                ):
                    return redirect(next_url)
                return redirect("dashboard")
            messages.error(request, "Invalid email or password.")
        else:
            messages.error(request, "Invalid input.")
    else:
        form = LoginForm()
    return render(request, "accounts/login.html", {"form": form})


# Logout View
def logout_user(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("login_user")


# Dashboard (protected)
@login_required(login_url="login_user")
def dashboard(request):
    return render(request, "accounts/dashboard.html")