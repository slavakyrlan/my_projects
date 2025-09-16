from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Разрешение для проверки роли администратора."""

    def has_permission(self, request, view):
        """Проверяет, имеет ли пользователь разрешение на доступ."""
        if not request.user.is_authenticated:
            return False
        return request.user.is_admin or request.user.is_superuser

    message = 'Доступ разрешен только администраторам.'


class IsAdminOrReadOnly(permissions.BasePermission):
    """Разрешение, которое разрешает только чтение для всех пользователей."""

    def has_permission(self, request, view):
        """Проверяет, разрешения пользователя на выполнение действия."""
        if request.method in permissions.SAFE_METHODS:
            return True
        if not request.user.is_authenticated:
            return False
        return request.user.is_admin or request.user.is_superuser

    message = 'Изменение контента доступно только администраторам.'


class IsAuthorModeratorAdminOrReadOnly(permissions.BasePermission):
    """Разрешение для проверки авторства, роли модератора и администратора."""

    def has_object_permission(self, request, view, obj):
        """Проверяет, имеет ли пользователь разрешение на доступ к объекту."""
        return (request.method in permissions.SAFE_METHODS
                or obj.author == request.user
                or request.user.is_moderator
                or request.user.is_admin)


class IsAdminModeratorOwnerOrReadOnly(permissions.BasePermission):
    """Разрешение позволяющее редактировать владельцу, модератору и админу."""

    def has_object_permission(self, request, view, obj):
        """Проверяет разрешения пользователя  на доступ к объекту."""
        return (request.method in permissions.SAFE_METHODS
                or request.user.is_admin
                or request.user.is_moderator
                or obj.author == request.user)

    def has_permission(self, request, view):
        """Проверяет разрешения пользователя на выполнение действия."""
        return (request.method in permissions.SAFE_METHODS
                or request.user.is_authenticated)
