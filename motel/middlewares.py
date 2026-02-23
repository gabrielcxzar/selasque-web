from django.core.cache import cache
from django.http import HttpResponse
from django.conf import settings


class LimiteCadastrosSimultaneosMiddleware:
    caminhos_monitorados = [
        '/clientes/novo/',
        '/funcionarios/novo/',
    ]

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        precisa_controlar = request.method == 'POST' and request.path in self.caminhos_monitorados

        if not precisa_controlar:
            return self.get_response(request)

        chave = 'cadastros_simultaneos'
        total = cache.get(chave, 0)

        if total >= settings.CADASTROS_SIMULTANEOS_MAX:
            return HttpResponse('Limite de 10 cadastros simultaneos atingido. Tente novamente.', status=429)

        cache.set(chave, total + 1, timeout=300)
        try:
            response = self.get_response(request)
            return response
        finally:
            atual = cache.get(chave, 0)
            cache.set(chave, max(atual - 1, 0), timeout=300)
