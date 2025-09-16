from datetime import datetime
from django.contrib.auth import get_user_model
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from api.constant import (
    LENGTH_DISPLAYED_TEXT,
    MAX_LENGTH_FOR_NAME,
    MAX_LENGTH_FOR_SLUG,
    MAX_VALUE_SCORE,
    MIN_VALUE_SCORE
)

User = get_user_model()


def get_year():
    return datetime.now().year


class AbstractModel(models.Model):
    """Абстрактная модель."""
    name = models.CharField('Название категории',
                            max_length=MAX_LENGTH_FOR_NAME)
    slug = models.SlugField('Слаг',
                            max_length=MAX_LENGTH_FOR_SLUG,
                            unique=True)

    class Meta:
        abstract = True


class Category(AbstractModel):
    """Модель для категории произведений."""

    class Meta:
        ordering = ('name',)
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Genre(AbstractModel):
    """Модель для жанра произведений."""

    class Meta:
        ordering = ('name',)
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'

    def __str__(self):
        return self.name


class Title(models.Model):
    """Модель для произведения."""
    name = models.CharField('Название',
                            max_length=MAX_LENGTH_FOR_NAME)
    year = models.PositiveSmallIntegerField('Год выпуска', db_index=True,
                                            validators=(MaxValueValidator(
                                                get_year),))
    description = models.TextField('Описание',
                                   blank=True, null=True)
    genre = models.ManyToManyField(Genre, 'Жанр', blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        related_name='titles',
        blank=True,
        null=True
    )

    class Meta:
        ordering = ('name',)
        verbose_name = 'Произведение'
        verbose_name_plural = 'Произведения'

    def __str__(self):
        return self.name


class Review(models.Model):
    """Класс отзывов."""

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Автор'
    )
    title = models.ForeignKey(
        Title,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Произведение',
        null=True
    )
    text = models.TextField(verbose_name='Текст отзыва')
    pub_date = models.DateTimeField(
        verbose_name='Дата публикации',
        auto_now_add=True
    )
    score = models.PositiveSmallIntegerField(
        verbose_name='Оценка',
        validators=[
            MinValueValidator(MIN_VALUE_SCORE,
                              message='Введенная оценка ниже допустимой'),
            MaxValueValidator(MAX_VALUE_SCORE,
                              message='Введенная оценка выше допустимой')
        ]
    )

    class Meta:
        ordering = ('-pub_date',)
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        constraints = (
            models.UniqueConstraint(
                fields=['author', 'title'],
                name='unique_author_title'
            ),
        )

    def __str__(self):
        return f'{self.author}: {self.text[:LENGTH_DISPLAYED_TEXT]}'


class Comment(models.Model):
    """Класс комментариев."""

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Автор'
    )
    text = models.TextField(verbose_name='Текст комментария')
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Отзыв'
    )
    pub_date = models.DateTimeField(
        verbose_name='Дата публикации',
        auto_now_add=True
    )

    class Meta:
        ordering = ('-pub_date',)
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'

    def __str__(self):
        return f'{self.author}: {self.text[:LENGTH_DISPLAYED_TEXT]}'
