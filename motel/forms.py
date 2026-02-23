from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Cliente, Funcionario, Hospedagem, Quarto


class FormularioLogin(AuthenticationForm):
    username = forms.CharField(label='Usuario')
    password = forms.CharField(label='Senha', widget=forms.PasswordInput)


class ClienteFormulario(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = [
            'nome',
            'email',
            'telefone',
            'documento',
            'cep',
            'endereco',
            'cidade',
            'estado',
        ]


class FuncionarioFormulario(forms.ModelForm):
    class Meta:
        model = Funcionario
        fields = ['nome', 'email', 'telefone', 'cargo', 'ativo']


class QuartoFormulario(forms.ModelForm):
    class Meta:
        model = Quarto
        fields = ['numero', 'tipo', 'preco_base', 'disponivel']


class CheckinFormulario(forms.ModelForm):
    class Meta:
        model = Hospedagem
        fields = [
            'cliente',
            'quarto',
            'placa_veiculo',
            'quantidade_pessoas_carro',
            'quantidade_pessoas_quarto',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['quarto'].queryset = Quarto.objects.filter(disponivel=True)

    def save(self, commit=True):
        hospedagem = super().save(commit=False)
        hospedagem.valor_diaria = hospedagem.quarto.preco_atual()
        if commit:
            hospedagem.save()
            hospedagem.quarto.disponivel = False
            hospedagem.quarto.save(update_fields=['disponivel'])
        return hospedagem
