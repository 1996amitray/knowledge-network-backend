from django.db import models
from django.contrib.auth.models import AbstractUser
from .manager import CustomUserManager
from django.utils.translation import gettext_lazy as _


class Region(models.Model):
    
    class RegionChoices(models.TextChoices):
        # Database Value | Human-Readable Name
        NA = "NA", "North America"
        AS = "ASIA", "ASIA"
        SA = "SA", "South America"
        EU = "EU", "EUROPE"
        AU = "AU", "AUSTRALIA"
        AF = "AF", "AFRICA"
    
    name = models.CharField(max_length=30, choices=RegionChoices, default="EU", unique=True)
    
    def __str__(self):
        return str(self.name)


class CustomUser(AbstractUser):
    
    username=None
    
    email = models.EmailField(_("email address"), unique=True)
    first_name = models.CharField(_("first name"), max_length=150)
    last_name = models.CharField(_("last name"), max_length=150)
    region = models.ForeignKey(Region, on_delete=models.SET_NULL, null=True, blank=True)
    
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]
    
    objects = CustomUserManager()
    
    def __str__(self):
        return self.email