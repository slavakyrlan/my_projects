from rest_framework import mixins, viewsets


class CustomViewSet(mixins.ListModelMixin, mixins.CreateModelMixin,
                    mixins.DestroyModelMixin, viewsets.GenericViewSet):
    """Кастомный ViewSet, объединяющий действия списка, создания и удаления."""
