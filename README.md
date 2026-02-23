# Sistema de Motel - Django

Projeto web simples em Django com foco academico (1o semestre), cobrindo login, CRUD, check-in/checkout, limpeza automatica, dashboard e relatorio.

## Como rodar

1. Criar ambiente virtual (opcional):
   - `python -m venv .venv`
   - `.venv\\Scripts\\activate`
2. Instalar dependencias:
   - `pip install -r requirements.txt`
3. Migrar banco:
   - `python manage.py migrate`
4. Criar usuario de acesso:
   - `python manage.py createsuperuser`
5. Executar:
   - `python manage.py runserver`
6. Abrir: `http://127.0.0.1:8000/`

## Requisitos atendidos

- Login por usuario e senha (senha criptografada automaticamente pelo Django).
- Cadastro de clientes e funcionarios.
- Notificacao de conclusao de cadastro por e-mail (backend console por padrao).
- Controle de placa e quantidade de pessoas no carro no check-in.
- Programacao automatica de limpeza apos checkout.
- Regra de promocao quando ocupacao geral fica abaixo de 40%.
- Regra de capacidade por tipo de quarto:
  - Simples/Luxo: ate 2
  - Suite Master: ate 4
  - Suite Presidencial: ate 5
- 7+ telas implementadas.
- CRUD completo (inserir, editar, excluir) em clientes, funcionarios e quartos.
- Consumo de 2 APIs externas:
  - ViaCEP (preenchimento de endereco)
  - AwesomeAPI + Open-Meteo no dashboard
- Tela de relatorio (tabela com filtro e ordenacao em JS).
- Tela de dashboard.

## Disponibilidade e simultaneidade

- Disponibilidade mensal de 99% depende de deploy com monitoramento e infraestrutura em producao.
- Sistema possui limite configuravel de `10` cadastros simultaneos via middleware (`CADASTROS_SIMULTANEOS_MAX`).

## Configuracao de e-mail real (opcional)

Defina variaveis de ambiente:
- `EMAIL_BACKEND`
- `EMAIL_HOST`
- `EMAIL_PORT`
- `EMAIL_USE_TLS`
- `EMAIL_HOST_USER`
- `EMAIL_HOST_PASSWORD`
- `DEFAULT_FROM_EMAIL`
