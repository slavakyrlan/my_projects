from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator, UniqueValidator

from reviews.models import Category, Comment, Genre, Review, Title
from users.models import User

from .constant import (
    MAX_LENGTH_EMAIL,
    MAX_LENGTH_FIRSTNAME,
    MAX_LENGTH_LASTNAME,
    MAX_LENGTH_USERNAME
)
from .utils import CurrentTitleDefault, validate_username_custom


class ReviewSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Review."""

    title = serializers.HiddenField(
        default=CurrentTitleDefault())

    author = serializers.SlugRelatedField(
        default=serializers.CurrentUserDefault(),
        read_only=True,
        slug_field='username'
    )

    class Meta:
        model = Review
        fields = '__all__'
        validators = [
            UniqueTogetherValidator(
                queryset=Review.objects.all(),
                fields=('author', 'title'),
                message='''Вы не можете добавить более одного отзыва
                на произведение'''
            )
        ]


class CommentSerializer(serializers.ModelSerializer):
    """Сериализатор объектов класса Comment."""

    review = serializers.SlugRelatedField(
        slug_field='text',
        read_only=True
    )
    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True
    )

    class Meta:
        model = Comment
        fields = '__all__'


class SignupSerializer(serializers.ModelSerializer):
    """Сериализатор для регистрации нового пользователя."""

    email = serializers.EmailField(
        max_length=MAX_LENGTH_EMAIL,
        required=True
    )
    username = serializers.CharField(
        max_length=MAX_LENGTH_USERNAME,
        required=True,
        validators=[validate_username_custom]
    )

    class Meta:
        model = User
        fields = ('email', 'username')

    def validate(self, data):
        """Проверка уникальности email и username."""
        username = data.get('username')
        email = data.get('email')

        if User.objects.filter(username=username, email=email).exists():
            return data

        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError(
                {'email': 'Этот email уже используется другим пользователем'}
            )

        if User.objects.filter(username=username).exists():
            raise serializers.ValidationError(
                {'username': 'Это имя пользователя уже занято'}
            )

        return data


class AdminUserSerializer(serializers.ModelSerializer):
    """Сериализатор для обновления данных пользователя администратором."""

    email = serializers.EmailField(
        max_length=MAX_LENGTH_EMAIL,
        required=True,
        validators=[UniqueValidator(
            queryset=User.objects.all(),
            message="Пользователь с таким email уже существует")]
    )
    username = serializers.CharField(
        max_length=MAX_LENGTH_USERNAME,
        required=True,
        validators=[validate_username_custom,
                    UniqueValidator(
                        queryset=User.objects.all(),
                        message="Пользователь с таким username уже существует")
                    ]
    )
    first_name = serializers.CharField(
        max_length=MAX_LENGTH_FIRSTNAME,
        required=False
    )
    last_name = serializers.CharField(
        max_length=MAX_LENGTH_LASTNAME,
        required=False
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'bio',
                  'role')


class TokenSerializer(serializers.Serializer):
    """Сериализатор для аутентификации по токену."""

    username = serializers.CharField(max_length=MAX_LENGTH_USERNAME)
    confirmation_code = serializers.CharField()

    def validate_username(self, value):
        """Проверяет имя на соответствие пользовательским требованиям."""
        return validate_username_custom(value)


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для модели User."""

    username = serializers.CharField(
        max_length=MAX_LENGTH_USERNAME,
        validators=[validate_username_custom]
    )
    email = serializers.EmailField(
        max_length=MAX_LENGTH_EMAIL
    )
    first_name = serializers.CharField(
        max_length=MAX_LENGTH_FIRSTNAME,
        required=False
    )
    last_name = serializers.CharField(
        max_length=MAX_LENGTH_LASTNAME,
        required=False
    )

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name',
            'last_name', 'bio', 'role'
        )
        read_only_fields = ('role',)


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор для модели Category."""

    class Meta:
        model = Category
        fields = ('name', 'slug')


class GenreSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Genre."""

    class Meta:
        model = Genre
        fields = ('name', 'slug')


class CategoryField(serializers.SlugRelatedField):
    """Кастомное поле для сериализации категории по слагу."""

    def to_representation(self, value):
        serializer = CategorySerializer(value)
        return serializer.data


class GenreField(serializers.SlugRelatedField):
    """Кастомное поле для сериализации жанра по слагу."""

    def to_representation(self, value):
        serializer = GenreSerializer(value)
        return serializer.data


class TitleSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Title."""

    category = CategoryField(
        slug_field='slug',
        queryset=Category.objects.all(),
        required=False
    )
    genre = GenreField(
        slug_field='slug',
        queryset=Genre.objects.all(),
        many=True
    )
    rating = serializers.ReadOnlyField()

    class Meta:
        model = Title
        fields = ('id', 'name', 'year', 'category', 'genre', 'description',
                  'rating')
