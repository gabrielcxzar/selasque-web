from django.contrib import admin

from .models import Cliente, Funcionario, Hospedagem, LimpezaQuarto, Quarto


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nome', 'email', 'telefone', 'documento')
    search_fields = ('nome', 'email', 'documento')


@admin.register(Funcionario)
class FuncionarioAdmin(admin.ModelAdmin):
    list_display = ('nome', 'email', 'cargo', 'ativo')
    list_filter = ('ativo', 'cargo')
    search_fields = ('nome', 'email', 'cargo')


@admin.register(Quarto)
class QuartoAdmin(admin.ModelAdmin):
    list_display = ('numero', 'tipo', 'preco_base', 'disponivel')
    list_filter = ('tipo', 'disponivel')


@admin.register(Hospedagem)
class HospedagemAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'quarto', 'status', 'checkin', 'checkout')
    list_filter = ('status',)


@admin.register(LimpezaQuarto)
class LimpezaQuartoAdmin(admin.ModelAdmin):
    list_display = ('quarto', 'status', 'horario_programado')
    list_filter = ('status',)
