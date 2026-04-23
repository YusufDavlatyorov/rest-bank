from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.

class Users(AbstractUser):
    phone_number = models.BigIntegerField(unique=True)
    ROLES = (
        ('ADMIN', 'Admin'),
        ('USER', 'User')
    )
    USERNAME_FIELD = 'phone_number' 
    REQUIRED_FIELDS = ['username']
    role = models.CharField(max_length=10, choices=ROLES, default='USER')

    def __str__(self):
        return str(self.phone_number)

