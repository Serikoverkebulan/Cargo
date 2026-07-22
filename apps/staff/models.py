import random
import string
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None
    email = models.EmailField(
        unique=True,
        verbose_name="Email",
        help_text="Email пользователя"
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    objects = UserManager()

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"


class BaseModel(models.Model):
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="Дата создания",
        help_text="Дата и время создания записи"
    )
    updated_at = models.DateTimeField(
        auto_now=True, 
        verbose_name="Дата обновления",
        help_text="Дата и время последнего обновления записи"
    )

    class Meta:
        abstract = True
class Shelf(BaseModel):
    row = models.CharField(
        max_length=3,
        verbose_name='Ряд',
        help_text='Ряд полок'
    )
    number = models.IntegerField(
        verbose_name='Номер полки',
        help_text='Номер полки в ряду'
    )
    description = models.TextField(
        max_length='500',
         verbose_name='Описание',
        help_text='Описание полки',
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.row} - {self.number}"
    
    class Meta:
        verbose_name = "Полка"
        verbose_name_plural = "Полки"

class Item(BaseModel):
    status_choices = [
        ('IN_TRANSIT', 'В пути'),
        ('ARRIVED', 'Прибыл на склад'),
        ('ON_SHELF', 'Лежит на складе'),
        ('READY_FOR_PICKUP', 'Готов к выдаче'),
        ('ISSUED', 'Выдан клиенту'),
        ('RETURNED', 'Возврат')
    ]
    code = models.CharField(
        max_length=20,
        verbose_name="Код",
        help_text="Код товара",
        unique=True,
        blank=True,
        null=True
    )
    title = models.CharField(
        max_length=200,
        verbose_name="Название",
        help_text="Название товара"
    )
    shelf = models.ForeignKey(
        Shelf,
        on_delete=models.SET_NULL,
        verbose_name="Полка",
        help_text="Полка товара",
        null=True,
        blank=True
    )
    status = models.CharField(
        max_length=20,
        verbose_name='Статус',
        help_text='Статус товара',
        choices=status_choices,
        default='IN_TRANSIT'
    )
    def __str__(self):
        return f"{self.code} - {self.title}"
    
    def save(self, *args, **kwargs):
        if not self.code:
            characters = string.ascii_uppercase + string.digits
            self.code = 'CT-'
            for i in range(8):
                self.code += random.choice(characters)
        super().save(*args, **kwargs)


    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
