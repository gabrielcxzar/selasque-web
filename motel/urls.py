from django.urls import path

from .views import (
    LoginSistemaView,
    agenda_limpezas,
    buscar_cep,
    dashboard,
    editar_cliente,
    editar_funcionario,
    editar_quarto,
    excluir_cliente,
    excluir_funcionario,
    excluir_quarto,
    listar_clientes,
    listar_funcionarios,
    listar_hospedagens,
    listar_quartos,
    novo_cliente,
    novo_funcionario,
    novo_quarto,
    realizar_checkin,
    realizar_checkout,
    relatorio_ocupacao,
    sair_sistema,
)

urlpatterns = [
    path('', LoginSistemaView.as_view(), name='login'),
    path('logout/', sair_sistema, name='logout'),
    path('dashboard/', dashboard, name='dashboard'),

    path('clientes/', listar_clientes, name='clientes_lista'),
    path('clientes/novo/', novo_cliente, name='cliente_novo'),
    path('clientes/<int:cliente_id>/editar/', editar_cliente, name='cliente_editar'),
    path('clientes/<int:cliente_id>/excluir/', excluir_cliente, name='cliente_excluir'),

    path('funcionarios/', listar_funcionarios, name='funcionarios_lista'),
    path('funcionarios/novo/', novo_funcionario, name='funcionario_novo'),
    path('funcionarios/<int:funcionario_id>/editar/', editar_funcionario, name='funcionario_editar'),
    path('funcionarios/<int:funcionario_id>/excluir/', excluir_funcionario, name='funcionario_excluir'),

    path('quartos/', listar_quartos, name='quartos_lista'),
    path('quartos/novo/', novo_quarto, name='quarto_novo'),
    path('quartos/<int:quarto_id>/editar/', editar_quarto, name='quarto_editar'),
    path('quartos/<int:quarto_id>/excluir/', excluir_quarto, name='quarto_excluir'),

    path('hospedagens/checkin/', realizar_checkin, name='checkin'),
    path('hospedagens/', listar_hospedagens, name='hospedagens_lista'),
    path('hospedagens/<int:hospedagem_id>/checkout/', realizar_checkout, name='checkout'),

    path('limpezas/', agenda_limpezas, name='limpezas_lista'),
    path('relatorios/ocupacao/', relatorio_ocupacao, name='relatorio_ocupacao'),

    path('api/cep/', buscar_cep, name='api_buscar_cep'),
]
