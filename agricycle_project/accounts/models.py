from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    ACCOUNT_TYPES = [
        ("farmer", "Farmer"),
        ("buyer", "Buyer"),
        ("community", "Community Organization"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    contact_number = models.CharField(max_length=20)
    address = models.CharField("Address / Barangay", max_length=255)
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.account_type})"
