from django.contrib.auth.models import AbstractUser
from django.db import models

from api.constant import (
    LENGTH_CONFIRMATION_CODE, MAX_LENGTH_EMAIL,
    MAX_LENGTH_ROLE, MAX_LENGTH_USERNAME, ROLES,
    ROLE_ADMIN, ROLE_MODERATOR, ROLE_USER
)


class User(AbstractUser):
    """Модель пользователя, расширяющая стандартную модель AbstractUser."""

    username = models.CharField(
        'Никнейм',
        max_length=MAX_LENGTH_USERNAME,
        unique=True
    )
    email = models.EmailField(
        'Адрес электронной почты',
        max_length=MAX_LENGTH_EMAIL,
        unique=True
    )
    bio = models.TextField(
        'Биография',
        blank=True
    )
    role = models.CharField(
        'Роль пользователя',
        max_length=MAX_LENGTH_ROLE,
        choices=ROLES,
        default=ROLE_USER
    )
    confirmation_code = models.CharField(
        'Код подтверждения',
        max_length=LENGTH_CONFIRMATION_CODE,
        blank=True,
        null=True
    )

    REQUIRED_FIELDS = ('email',)

    class Meta:
        ordering = ('username',)
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.username

    @property
    def is_admin(self):
        """Проверяет, является ли пользователь администратором."""
        return self.role == ROLE_ADMIN or self.is_superuser

    @property
    def is_moderator(self):
        """Проверяет, является ли пользователь модератором."""
        return self.role == ROLE_MODERATOR
