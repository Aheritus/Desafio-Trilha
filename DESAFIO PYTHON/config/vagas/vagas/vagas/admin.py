from django.contrib import admin
from .models import Vaga

@admin.register(Vaga)
class VagaAdmin(admin.ModelAdmin):
    list_display = ("titulo", "empresa", "salario", "modalidade", "aberta", "publicada_em")
    list_filter = ("modalidade", "aberta")
    search_fields = ("titulo", "empresa", "descricao")