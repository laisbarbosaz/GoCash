from django.contrib import admin
from .models import ConteudoModulo, LeituraConteudo, Modulo


@admin.register(Modulo)
class ModuloAdmin(admin.ModelAdmin):
    list_display = ('nome_modulo', 'slug')
    prepopulated_fields = {'slug': ('nome_modulo',)}


admin.site.register(ConteudoModulo)
