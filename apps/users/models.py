from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Bhai, user ka Email hona compulsory hai!")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password) # 🔒 PBKDF2 Hashing under the hood, no plaintext!
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')
        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('OPERATOR', 'Warehouse Operator'),
        ('CUSTOMER', 'Customer'),
    )

    email = models.EmailField(unique=True) # Strict requirement: Email must be unique
    first_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CUSTOMER')
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False) # Django admin panel compatibility ke liye

    objects = CustomUserManager()

    USERNAME_FIELD = 'email' # Email ko username ki jagah use karenge
    REQUIRED_FIELDS = [] # Email aur password ke alawa default kuch nahi chahiye

    def __str__(self):
        return f"{self.email} ({self.role})"