import random
import re
import string

from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404
from rest_framework import serializers

from reviews.models import Title
from .constant import LENGTH_CONFIRMATION_CODE


class CurrentTitleDefault:
    requires_context = True

    def __call__(self, serializer_field):
        title_id = serializer_field.context['view'].kwargs.get('title_id')
        return get_object_or_404(Title, id=title_id)

    def __repr__(self):
        return '%s()' % self.__class__.__name__


def custom_send_mail(email, confirmation_code):
    """Отправка письма с кодом подтверждения."""
    send_mail(
        'Код подтверждения YaMDb',
        f'Ваш код подтверждения: {confirmation_code}',
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )


def generate_confirmation_code():
    """Генерация кода подтверждения."""
    return ''.join(random.choices(string.ascii_letters + string.digits,
                                  k=LENGTH_CONFIRMATION_CODE))


def validate_username_custom(value):
    """Валидация имени пользователя."""
    if not re.match(r'^[\w.@+-]+$', value):
        raise serializers.ValidationError(
            '''Имя пользователя может содержать только буквы,
            цифры и знаки @/./+/-/_'''
        )
    if value.lower() == 'me':
        raise serializers.ValidationError(
            'Имя пользователя "me" не разрешено'
        )
    return value
