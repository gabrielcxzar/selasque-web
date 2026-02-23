from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Cliente, Hospedagem, LimpezaQuarto, Quarto


class RegrasNegocioTestes(TestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(
            nome='Cliente Teste',
            email='cliente@teste.com',
            telefone='11999999999',
            documento='12345678900',
        )

    def test_limite_pessoas_por_quarto(self):
        quarto = Quarto.objects.create(numero=101, tipo=Quarto.TIPO_SIMPLES, preco_base=Decimal('100.00'))
        hospedagem = Hospedagem(
            cliente=self.cliente,
            quarto=quarto,
            placa_veiculo='ABC1234',
            quantidade_pessoas_carro=3,
            quantidade_pessoas_quarto=3,
            valor_diaria=Decimal('100.00'),
        )
        with self.assertRaises(ValidationError):
            hospedagem.clean()

    def test_checkout_programa_limpeza(self):
        quarto = Quarto.objects.create(numero=102, tipo=Quarto.TIPO_LUXO, preco_base=Decimal('150.00'), disponivel=False)
        hospedagem = Hospedagem.objects.create(
            cliente=self.cliente,
            quarto=quarto,
            placa_veiculo='DEF1234',
            quantidade_pessoas_carro=2,
            quantidade_pessoas_quarto=2,
            valor_diaria=Decimal('150.00'),
        )

        hospedagem.finalizar_checkout()

        hospedagem.refresh_from_db()
        quarto.refresh_from_db()

        self.assertEqual(hospedagem.status, Hospedagem.STATUS_FINALIZADA)
        self.assertTrue(quarto.disponivel)
        self.assertEqual(LimpezaQuarto.objects.count(), 1)
