# Project Manager API

API REST desenvolvida em **FastAPI** para gerenciamento de projetos e tarefas, inspirada em ferramentas como Jira e Bitrix. O objetivo é servir futuramente como back-end de um sistema visual de gestão de projetos (estilo quadro Kanban), com controle de usuários, times, permissões e autenticação.

Este projeto foi construído como parte de um processo de transição de carreira para a área de tecnologia, com foco em consolidar boas práticas de desenvolvimento back-end: modelagem relacional, autenticação segura, controle de acesso por papel e organização de código.

## Funcionalidades implementadas

- **Usuários**
  - Cadastro de usuários (`POST /users`)
  - Login com geração de token JWT (`POST /login`)
  - Consulta do próprio perfil autenticado (`GET /me`)
  - Senhas armazenadas com hash via `bcrypt` (nunca em texto puro)

- **Autenticação e autorização**
  - Autenticação via JWT (`Bearer Token`)
  - Controle de acesso por papel (`admin` / `common`)
  - Chave de assinatura do token gerenciada via variável de ambiente (`.env`)

- **Projetos**
  - Criação de projetos com definição automática do dono (usuário autenticado) e associação de equipe (`POST /projects`)
  - Listagem de projetos com regras por papel (`GET /projects`):
    - `admin`: visualiza todos os projetos do sistema
    - `common`: visualiza projetos próprios e projetos em que participa como membro da equipe

## Em desenvolvimento

- CRUD completo de tarefas (`Task`), vinculadas a um projeto
- Atualização e remoção de projetos e usuários
- Atribuição de responsáveis por tarefa
- Regras de permissão mais granulares (ex: apenas o dono do projeto pode editá-lo; membros da equipe podem atualizar o status de tarefas)

## Stack técnica

- **Python 3** + **FastAPI**
- **SQLAlchemy** (ORM) + **SQLite** (banco de dados local, para desenvolvimento)
- **Pydantic** (validação e serialização de dados)
- **PyJWT** (geração e verificação de tokens JWT)
- **bcrypt** (hash de senhas)
- **python-dotenv** (variáveis de ambiente)
- **Uvicorn** (servidor ASGI)

## Estrutura do projeto

```
app/
├── __init__.py
├── database.py     # engine, sessão do banco (SessionLocal) e Base declarativa
├── models.py       # modelos SQLAlchemy (User, Project, Task) e relacionamentos
├── schemas.py       # schemas Pydantic (validação de entrada e formatação de saída)
└── main.py         # instância do FastAPI e definição dos endpoints
requirements.txt
.env.example
.gitignore
```

## Como rodar o projeto localmente

1. Clone o repositório e acesse a pasta do projeto.

2. Crie e ative um ambiente virtual:
   ```
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Linux/Mac
   ```

3. Instale as dependências:
   ```
   pip install -r requirements.txt
   ```

4. Crie um arquivo `.env` na raiz do projeto (use `.env.example` como referência) com sua própria chave secreta:
   ```
   SECRET_KEY=sua_chave_secreta_aqui
   ```

5. Rode o servidor:
   ```
   uvicorn app.main:app --reload
   ```

6. Acesse a documentação interativa (Swagger UI) em:
   ```
   http://127.0.0.1:8000/docs
   ```

## Endpoints principais

| Método | Rota        | Descrição                                              | Autenticação |
|--------|-------------|----------------------------------------------------------|:---:|
| POST   | `/users`    | Cria um novo usuário                                     | Não |
| POST   | `/login`    | Autentica o usuário e retorna um token JWT                | Não |
| GET    | `/me`       | Retorna os dados do usuário autenticado                   | Sim |
| POST   | `/projects` | Cria um novo projeto (o usuário autenticado vira o dono)  | Sim |
| GET    | `/projects` | Lista projetos conforme o papel do usuário autenticado     | Sim |

## Autor

Desenvolvido por Bruno Machado, como parte de um portfólio de transição de carreira para desenvolvimento back-end.