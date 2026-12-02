# Go Cash - Plataforma de Educação Financeira

Plataforma web gratuita de educação financeira para jovens a partir de 16 anos. O aluno estuda módulos curtos, faz atividades, ganha Cashs (pontuação) e acompanha o próprio progresso. A equipe (administradores) publica os conteúdos e acompanha o uso pelo painel.

## Tecnologias
- **Back-end:** Python + Django 6.1.1
- **Banco de dados:** PostgreSQL
- **Front-end:** HTML, CSS, JavaScript, Bootstrap 5 e Chart.js (gráficos)
- **API externa:** AwesomeAPI (cotações do dólar, euro e bitcoin)
- **E-mails:** Brevo (SMTP)
- **Deploy:** Render (https://gocash-qv0v.onrender.com/)

## O que foi implementado

### Requisitos funcionais (front-end e back-end integrados)
- **Contas e perfis:** cadastro de aluno, login, perfis Aluno, Administrador e Administrador principal, com permissões diferentes.
- **Segurança:** verificação em duas etapas por código no e-mail (pode ser ligada ou desligada no painel), recuperação de senha por link com identificador aleatório (UUID), e-mail guardado criptografado no banco (Fernet), painel sem e-mail e sem id na URL, logs de auditoria e registro das tentativas de acesso ao painel sem permissão.
- **Módulos de aprendizagem:** cada módulo é dividido em partes, lidas em ordem, com barra de progresso. A atividade só é liberada depois que o aluno lê todas as partes. Quem lê sem conta tem o progresso guardado e levado para a conta ao fazer login. URLs pelo nome (`/modulos/economia-global/`).
- **Atividades:** um quiz por módulo, 3 tentativas, resultado com as respostas certas e erradas.
- **Cashs e ranking:** 10 Cashs a cada 10% de acerto, contando só a melhor tentativa; ranking dos 10 alunos com mais Cashs na página inicial, só para quem autorizar no perfil.
- **Meu perfil:** ver os próprios dados, alterar nome e e-mail, participar do ranking e excluir a conta.
- **Cotações:** consumo da AwesomeAPI na tabela do módulo Economia Global e num resumo no fim da página inicial que convida para o módulo, com cache de 5 minutos e aviso caso a API esteja fora do ar.
- **Painel administrativo:** menu lateral próprio, acompanhamento dos alunos por módulo, ativar e desativar contas, alterar perfis.
- **LGPD:** Termos de Uso e Política de Privacidade, idade mínima de 16 anos e aceite registrado no cadastro.

### Validações e tratamento de entradas inválidas
- Cadastro: e-mail e confirmação iguais, e-mail único (também no banco, sem diferenciar maiúsculas), senha forte, aceite dos termos obrigatório.
- Login: senha errada, conta desativada e código de verificação expirado ou incorreto.
- Painel: pergunta com pelo menos 2 alternativas e exatamente 1 correta.
- Perfil: troca de e-mail e exclusão de conta exigem a senha atual.
- Mensagens de erro em português, ao lado de cada campo.

### Dashboard
- **Administrador:** Big Numbers (alunos ativos, atividades disponíveis, taxa de conclusão, Cashs acumulados e contas desativadas) e gráficos de novos cadastros por mês, situação dos alunos por módulo e Cashs acumulados por módulo.
- **Aluno (página inicial):** ranking, Minhas atividades (Cashs, concluídas, em andamento, tentativas), situação de cada atividade e as perguntas em que mais errou.
- Os números são calculados no servidor a partir do banco; os gráficos usam Chart.js e têm a opção "Ver em tabela".

### Persistência e regras de negócio
- Todos os dados ficam no PostgreSQL: usuários, perfis, módulos, partes lidas, atividades, tentativas, respostas e progresso.
- Regras aplicadas: leitura de todas as partes antes da atividade, limite de 3 tentativas, Cashs pela melhor tentativa, status da atividade (não iniciada, em andamento, concluída), um único Administrador principal, ranking só com consentimento e exclusão automática de contas desativadas há mais de 6 meses.

### Testes
- 179 testes automatizados.
- Rodar os testes: `python manage.py test`
- Ver a cobertura: `pip install coverage`, depois `coverage run manage.py test` e `coverage report`

## Como rodar localmente
1. Crie o ambiente virtual: `python -m venv venv`
2. Ative o ambiente virtual: `venv\Scripts\Activate`
3. Instale as dependências: `pip install -r requirements.txt`
4. Crie o banco `gocash_bd` no PostgreSQL.
5. Copie o `.env.example` para `.env` e preencha os valores:
   - `SECRET_KEY`: gere com `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`
   - `EMAIL_CHAVE`: chave que criptografa os e-mails no banco; gere com `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`
   - `EMAIL_CHAVE_BUSCA`: chave usada para procurar e-mails sem descriptografar; gere com `python -c "import secrets; print(secrets.token_urlsafe(32))"`
   - `DEBUG=True`
   - dados do PostgreSQL (`BD_...`), da Brevo (`EMAIL_...`) e a chave da AwesomeAPI (`AWESOMEAPI_TOKEN`)
6. Rode as migrações: `python manage.py migrate`
7. Crie um superusuário, com um e-mail real para receber o código de login: `python manage.py createsuperuser`
8. Defina o Administrador principal: `python manage.py definir_administrador_principal <usuario>`
9. Inicie o servidor: `python manage.py runserver`
10. Acesse `http://127.0.0.1:8000`
