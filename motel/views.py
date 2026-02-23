import requests
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.mail import send_mail
from django.db.models import Count, Q, Sum
from django.db.models.functions import ExtractMonth
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    CheckinFormulario,
    ClienteFormulario,
    FormularioLogin,
    FuncionarioFormulario,
    QuartoFormulario,
)
from .models import Cliente, Funcionario, Hospedagem, LimpezaQuarto, Quarto


class LoginSistemaView(LoginView):
    template_name = 'motel/login.html'
    authentication_form = FormularioLogin
    redirect_authenticated_user = True


@login_required
def sair_sistema(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    total_clientes = Cliente.objects.count()
    total_funcionarios = Funcionario.objects.count()
    quartos_total = Quarto.objects.count()
    quartos_ocupados = Quarto.objects.filter(disponivel=False).count()
    hospedagens_ativas = Hospedagem.objects.filter(status=Hospedagem.STATUS_ATIVA).count()

    cotacao_dolar = None
    temperatura_salvador = None
    cidade_clima = 'Salvador - BA'

    try:
        resposta_moeda = requests.get('https://economia.awesomeapi.com.br/last/USD-BRL', timeout=5)
        resposta_moeda.raise_for_status()
        cotacao_dolar = resposta_moeda.json()['USDBRL']['bid']
    except Exception:
        cotacao_dolar = 'indisponivel'

    try:
        resposta_clima = requests.get(
            'https://api.open-meteo.com/v1/forecast?latitude=-12.9777&longitude=-38.5016&current=temperature_2m',
            timeout=5,
        )
        resposta_clima.raise_for_status()
        temperatura_salvador = resposta_clima.json()['current']['temperature_2m']
    except Exception:
        temperatura_salvador = 'indisponivel'

    ano_atual = timezone.localdate().year
    meses = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    receita_por_mes = [0] * 12

    dados_receita = (
        Hospedagem.objects.filter(checkin__year=ano_atual)
        .annotate(mes=ExtractMonth('checkin'))
        .values('mes')
        .annotate(total=Sum('valor_diaria'))
        .order_by('mes')
    )

    for item in dados_receita:
        indice = (item['mes'] or 1) - 1
        receita_por_mes[indice] = float(item['total'] or 0)

    maior_receita = max(receita_por_mes) if any(receita_por_mes) else 0
    barras_receita = []
    for i, valor in enumerate(receita_por_mes):
        altura = round((valor / maior_receita) * 100, 2) if maior_receita else 5
        barras_receita.append({'mes': meses[i], 'valor': f'{valor:.2f}', 'altura': altura})

    contexto = {
        'total_clientes': total_clientes,
        'total_funcionarios': total_funcionarios,
        'quartos_total': quartos_total,
        'quartos_ocupados': quartos_ocupados,
        'hospedagens_ativas': hospedagens_ativas,
        'cotacao_dolar': cotacao_dolar,
        'temperatura_salvador': temperatura_salvador,
        'cidade_clima': cidade_clima,
        'barras_receita': barras_receita,
        'ano_receita': ano_atual,
    }
    return render(request, 'motel/dashboard.html', contexto)


@login_required
def listar_clientes(request):
    clientes = Cliente.objects.all()
    return render(request, 'motel/clientes_lista.html', {'clientes': clientes})


@login_required
def novo_cliente(request):
    if request.method == 'POST':
        formulario = ClienteFormulario(request.POST)
        if formulario.is_valid():
            cliente = formulario.save()
            send_mail(
                subject='Cadastro concluido no sistema do motel',
                message=f'Ola {cliente.nome}, seu cadastro foi concluido com sucesso.',
                from_email=None,
                recipient_list=[cliente.email],
                fail_silently=True,
            )
            messages.success(request, 'Cliente cadastrado e notificacao de email enviada.')
            return redirect('clientes_lista')
    else:
        formulario = ClienteFormulario()

    return render(request, 'motel/clientes_form.html', {'formulario': formulario, 'titulo': 'Novo cliente'})


@login_required
def editar_cliente(request, cliente_id):
    cliente = get_object_or_404(Cliente, pk=cliente_id)
    if request.method == 'POST':
        formulario = ClienteFormulario(request.POST, instance=cliente)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, 'Cliente alterado com sucesso.')
            return redirect('clientes_lista')
    else:
        formulario = ClienteFormulario(instance=cliente)

    return render(request, 'motel/clientes_form.html', {'formulario': formulario, 'titulo': 'Editar cliente'})


@login_required
def excluir_cliente(request, cliente_id):
    cliente = get_object_or_404(Cliente, pk=cliente_id)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente excluido com sucesso.')
        return redirect('clientes_lista')
    return render(request, 'motel/confirmar_exclusao.html', {'objeto': cliente, 'tipo': 'cliente'})


@login_required
def listar_funcionarios(request):
    funcionarios = Funcionario.objects.all()
    return render(request, 'motel/funcionarios_lista.html', {'funcionarios': funcionarios})


@login_required
def novo_funcionario(request):
    if request.method == 'POST':
        formulario = FuncionarioFormulario(request.POST)
        if formulario.is_valid():
            funcionario = formulario.save()
            send_mail(
                subject='Cadastro de funcionario concluido',
                message=f'Ola {funcionario.nome}, seu cadastro foi registrado no sistema.',
                from_email=None,
                recipient_list=[funcionario.email],
                fail_silently=True,
            )
            messages.success(request, 'Funcionario cadastrado com sucesso.')
            return redirect('funcionarios_lista')
    else:
        formulario = FuncionarioFormulario()

    return render(
        request,
        'motel/funcionarios_form.html',
        {'formulario': formulario, 'titulo': 'Novo funcionario'},
    )


@login_required
def editar_funcionario(request, funcionario_id):
    funcionario = get_object_or_404(Funcionario, pk=funcionario_id)
    if request.method == 'POST':
        formulario = FuncionarioFormulario(request.POST, instance=funcionario)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, 'Funcionario alterado com sucesso.')
            return redirect('funcionarios_lista')
    else:
        formulario = FuncionarioFormulario(instance=funcionario)

    return render(
        request,
        'motel/funcionarios_form.html',
        {'formulario': formulario, 'titulo': 'Editar funcionario'},
    )


@login_required
def excluir_funcionario(request, funcionario_id):
    funcionario = get_object_or_404(Funcionario, pk=funcionario_id)
    if request.method == 'POST':
        funcionario.delete()
        messages.success(request, 'Funcionario excluido com sucesso.')
        return redirect('funcionarios_lista')
    return render(request, 'motel/confirmar_exclusao.html', {'objeto': funcionario, 'tipo': 'funcionario'})


@login_required
def listar_quartos(request):
    quartos = Quarto.objects.all()
    return render(request, 'motel/quartos_lista.html', {'quartos': quartos})


@login_required
def novo_quarto(request):
    if request.method == 'POST':
        formulario = QuartoFormulario(request.POST)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, 'Quarto cadastrado com sucesso.')
            return redirect('quartos_lista')
    else:
        formulario = QuartoFormulario()

    return render(request, 'motel/quartos_form.html', {'formulario': formulario, 'titulo': 'Novo quarto'})


@login_required
def editar_quarto(request, quarto_id):
    quarto = get_object_or_404(Quarto, pk=quarto_id)
    if request.method == 'POST':
        formulario = QuartoFormulario(request.POST, instance=quarto)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, 'Quarto alterado com sucesso.')
            return redirect('quartos_lista')
    else:
        formulario = QuartoFormulario(instance=quarto)

    return render(request, 'motel/quartos_form.html', {'formulario': formulario, 'titulo': 'Editar quarto'})


@login_required
def excluir_quarto(request, quarto_id):
    quarto = get_object_or_404(Quarto, pk=quarto_id)
    if request.method == 'POST':
        quarto.delete()
        messages.success(request, 'Quarto excluido com sucesso.')
        return redirect('quartos_lista')
    return render(request, 'motel/confirmar_exclusao.html', {'objeto': quarto, 'tipo': 'quarto'})


@login_required
def realizar_checkin(request):
    if request.method == 'POST':
        formulario = CheckinFormulario(request.POST)
        if formulario.is_valid():
            hospedagem = formulario.save()
            messages.success(
                request,
                f'Check-in realizado no quarto {hospedagem.quarto.numero}. Valor da diaria: R$ {hospedagem.valor_diaria}',
            )
            return redirect('hospedagens_lista')
    else:
        formulario = CheckinFormulario()

    return render(request, 'motel/checkin_form.html', {'formulario': formulario})


@login_required
def listar_hospedagens(request):
    hospedagens = Hospedagem.objects.select_related('cliente', 'quarto').all()
    return render(request, 'motel/hospedagens_lista.html', {'hospedagens': hospedagens})


@login_required
def realizar_checkout(request, hospedagem_id):
    hospedagem = get_object_or_404(Hospedagem, pk=hospedagem_id)
    if request.method == 'POST':
        hospedagem.finalizar_checkout()
        messages.success(request, 'Checkout finalizado e limpeza programada automaticamente.')
    return redirect('hospedagens_lista')


@login_required
def agenda_limpezas(request):
    limpezas = LimpezaQuarto.objects.select_related('quarto', 'hospedagem').all()
    return render(request, 'motel/limpezas_lista.html', {'limpezas': limpezas})


@login_required
def relatorio_ocupacao(request):
    dados = (
        Quarto.objects.values('tipo')
        .annotate(
            total=Count('id'),
            ocupados=Count('id', filter=Q(disponivel=False)),
            livres=Count('id', filter=Q(disponivel=True)),
        )
        .order_by('tipo')
    )

    linhas = []
    for item in dados:
        total = item['total'] or 1
        taxa = round((item['ocupados'] / total) * 100, 2)
        linhas.append(
            {
                'tipo': dict(Quarto.TIPOS).get(item['tipo'], item['tipo']),
                'total': item['total'],
                'ocupados': item['ocupados'],
                'livres': item['livres'],
                'taxa': taxa,
            }
        )

    return render(request, 'motel/relatorio_ocupacao.html', {'linhas': linhas})


@login_required
def buscar_cep(request):
    cep = request.GET.get('cep', '').strip().replace('-', '')
    if len(cep) != 8 or not cep.isdigit():
        return JsonResponse({'erro': 'CEP invalido'}, status=400)

    try:
        resposta = requests.get(f'https://viacep.com.br/ws/{cep}/json/', timeout=5)
        resposta.raise_for_status()
        dados = resposta.json()
        if dados.get('erro'):
            return JsonResponse({'erro': 'CEP nao encontrado'}, status=404)
        return JsonResponse(dados)
    except Exception:
        return JsonResponse({'erro': 'Falha ao consultar API de CEP'}, status=503)
