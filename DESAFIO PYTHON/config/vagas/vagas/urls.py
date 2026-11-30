from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import VagaViewSet, resumo_vagas

router = DefaultRouter()
router.register(r"vagas", VagaViewSet, basename="vagas")

urlpatterns = [
    path("vagas/resumo/", resumo_vagas, name="resumo-vagas"),
    path("", include(router.urls)),
]