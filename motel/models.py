from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Cliente(models.Model):
    nome = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20)
    documento = models.CharField(max_length=20, unique=True)
    cep = models.CharField(max_length=9, blank=True)
    endereco = models.CharField(max_length=200, blank=True)
    cidade = models.CharField(max_length=120, blank=True)
    estado = models.CharField(max_length=2, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return self.nome


class Funcionario(models.Model):
    nome = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20)
    cargo = models.CharField(max_length=80)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return f'{self.nome} ({self.cargo})'


class Quarto(models.Model):
    TIPO_SIMPLES = 'simples'
    TIPO_LUXO = 'luxo'
    TIPO_SUITE_MASTER = 'suite_master'
    TIPO_SUITE_PRESIDENCIAL = 'suite_presidencial'

    TIPOS = [
        (TIPO_SIMPLES, 'Simples'),
        (TIPO_LUXO, 'Luxo'),
        (TIPO_SUITE_MASTER, 'Suite Master'),
        (TIPO_SUITE_PRESIDENCIAL, 'Suite Presidencial'),
    ]

    numero = models.PositiveIntegerField(unique=True)
    tipo = models.CharField(max_length=24, choices=TIPOS)
    preco_base = models.DecimalField(max_digits=10, decimal_places=2)
    disponivel = models.BooleanField(default=True)

    class Meta:
        ordering = ['numero']

    def __str__(self):
        return f'Quarto {self.numero} - {self.get_tipo_display()}'

    @property
    def capacidade_maxima(self):
        capacidades = {
            self.TIPO_SIMPLES: 2,
            self.TIPO_LUXO: 2,
            self.TIPO_SUITE_MASTER: 4,
            self.TIPO_SUITE_PRESIDENCIAL: 5,
        }
        return capacidades[self.tipo]

    def preco_atual(self):
        total_quartos = Quarto.objects.count()
        if total_quartos == 0:
            return self.preco_base

        ocupados = Quarto.objects.filter(disponivel=False).count()
        taxa_ocupacao = ocupados / total_quartos

        if taxa_ocupacao < 0.4:
            return (self.preco_base * Decimal('0.80')).quantize(Decimal('0.01'))

        return self.preco_base


class Hospedagem(models.Model):
    STATUS_ATIVA = 'ativa'
    STATUS_FINALIZADA = 'finalizada'

    STATUS_CHOICES = [
        (STATUS_ATIVA, 'Ativa'),
        (STATUS_FINALIZADA, 'Finalizada'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, related_name='hospedagens')
    quarto = models.ForeignKey(Quarto, on_delete=models.PROTECT, related_name='hospedagens')
    placa_veiculo = models.CharField(max_length=10)
    quantidade_pessoas_carro = models.PositiveIntegerField()
    quantidade_pessoas_quarto = models.PositiveIntegerField()
    valor_diaria = models.DecimalField(max_digits=10, decimal_places=2)
    checkin = models.DateTimeField(default=timezone.now)
    checkout = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=STATUS_ATIVA)

    class Meta:
        ordering = ['-checkin']

    def __str__(self):
        return f'Hospedagem #{self.id} - {self.cliente.nome}'

    def clean(self):
        capacidade = self.quarto.capacidade_maxima
        if self.quantidade_pessoas_quarto > capacidade:
            raise ValidationError(
                f'Esse quarto suporta ate {capacidade} pessoas, conforme regra de negocio.'
            )
        if self.quantidade_pessoas_quarto <= 0:
            raise ValidationError('A quantidade de pessoas no quarto deve ser maior que zero.')

    def finalizar_checkout(self):
        if self.status == self.STATUS_FINALIZADA:
            return

        self.status = self.STATUS_FINALIZADA
        self.checkout = timezone.now()
        self.quarto.disponivel = True
        self.quarto.save(update_fields=['disponivel'])
        self.save(update_fields=['status', 'checkout'])

        LimpezaQuarto.objects.create(
            quarto=self.quarto,
            hospedagem=self,
            horario_programado=timezone.now() + timedelta(hours=1),
        )


class LimpezaQuarto(models.Model):
    STATUS_PENDENTE = 'pendente'
    STATUS_CONCLUIDA = 'concluida'

    STATUS_CHOICES = [
        (STATUS_PENDENTE, 'Pendente'),
        (STATUS_CONCLUIDA, 'Concluida'),
    ]

    quarto = models.ForeignKey(Quarto, on_delete=models.CASCADE)
    hospedagem = models.OneToOneField(Hospedagem, on_delete=models.CASCADE)
    horario_programado = models.DateTimeField()
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=STATUS_PENDENTE)

    class Meta:
        ordering = ['horario_programado']

    def __str__(self):
        return f'Limpeza quarto {self.quarto.numero} - {self.status}'
