# Project Manager API

API REST desenvolvida em **FastAPI** para gerenciamento de projetos e tarefas, inspirada em ferramentas como Jira e Bitrix. O objetivo é servir futuramente como back-end de um sistema visual de gestão de projetos (estilo quadro Kanban), com controle de usuários, times, permissões e autenticação.

Este projeto foi construído como parte de um processo de transição de carreira para a área de tecnologia, com foco em consolidar boas práticas de desenvolvimento back-end: modelagem relacional, autenticação segura, controle de acesso por papel e organização de código.

## Funcionalidades implementadas

- **Usuários** — CRUD completo
  - Cadastro, listagem, busca por id, atualização parcial e remoção
  - Senhas armazenadas com hash via `bcrypt` (nunca em texto puro)
  - Um usuário só edita/remove o próprio perfil (exceto `admin`, que pode gerenciar qualquer um)
  - Remoção bloqueada se o usuário for dono de algum projeto (evita órfãos no banco)

- **Autenticação e autorização**
  - Login com geração de token JWT (`POST /login`)
  - Autenticação via `Bearer Token` em todos os endpoints protegidos
  - Controle de acesso por papel (`admin` / `common`)
  - Chave de assinatura do token gerenciada via variável de ambiente (`.env`)

- **Projetos** — CRUD completo
  - Criação com definição automática do dono (usuário autenticado) e associação de equipe
  - Listagem com regras por papel: `admin` vê todos os projetos; `common` vê os próprios e os que participa como membro da equipe
  - Atualização parcial e exclusão restritas ao dono do projeto
  - Exclusão de um projeto remove suas tarefas em cascata

- **Tarefas** — CRUD completo
  - Criação vinculada a um projeto, restrita ao dono do projeto
  - Responsáveis pela tarefa precisam pertencer à equipe do projeto (validado no servidor)
  - Listagem por projeto (dono ou membros da equipe) e listagem pessoal (`/me/tasks`, tarefas onde o usuário é responsável, entre projetos diferentes)
  - Atualização completa restrita ao dono do projeto; atualização de status liberada para os responsáveis pela tarefa
  - Exclusão restrita ao dono do projeto

## Em desenvolvimento / próximos passos

- Endpoint dedicado para gerenciar a equipe de um projeto (adicionar/remover membros após a criação)
- Papéis mais granulares dentro de um projeto (ex: owner/admin/common por projeto, não só globalmente)
- Endpoint de promoção de usuário a `admin`

## Ideias futuras

- Sistema de conexões entre usuários (buscar e convidar pessoas para projetos, em um modelo mais próximo de rede social)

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

## Endpoints

### Autenticação

| Método | Rota      | Descrição                                  | Autenticação |
|--------|-----------|-----------------------------------------------|:---:|
| POST   | `/login`  | Autentica o usuário e retorna um token JWT     | Não |
| GET    | `/me`     | Retorna os dados do usuário autenticado        | Sim |
| GET    | `/me/tasks` | Lista as tarefas em que o usuário autenticado é responsável | Sim |

### Usuários

| Método | Rota                | Descrição                                                 | Autenticação |
|--------|----------------------|--------------------------------------------------------------|:---:|
| POST   | `/users`             | Cria um novo usuário                                          | Não |
| GET    | `/users`             | Lista todos os usuários                                       | Sim |
| GET    | `/users/{user_id}`   | Busca um usuário específico                                    | Sim |
| PATCH  | `/users/{user_id}`   | Atualiza dados do usuário (parcial)                            | Sim |
| DELETE | `/users/{user_id}`   | Remove um usuário (bloqueado se for dono de projetos)           | Sim |

### Projetos

| Método | Rota                    | Descrição                                              | Autenticação |
|--------|--------------------------|------------------------------------------------------------|:---:|
| POST   | `/projects`              | Cria um novo projeto (o usuário autenticado vira o dono) | Sim |
| GET    | `/projects`              | Lista projetos conforme o papel do usuário autenticado    | Sim |
| PATCH  | `/projects/{project_id}` | Atualiza dados do projeto (parcial, apenas o dono)         | Sim |
| DELETE | `/projects/{project_id}` | Remove um projeto e suas tarefas em cascata (apenas o dono) | Sim |

### Tarefas

| Método | Rota                                                     | Descrição                                                     | Autenticação |
|--------|-----------------------------------------------------------|--------------------------------------------------------------------|:---:|
| POST   | `/projects/{project_id}/tasks`                             | Cria uma tarefa vinculada a um projeto (apenas o dono)                | Sim |
| GET    | `/projects/{project_id}/tasks`                             | Lista as tarefas de um projeto (dono ou membros da equipe)             | Sim |
| PATCH  | `/projects/{project_id}/tasks/{task_id}`                   | Atualiza uma tarefa (parcial, apenas o dono do projeto)                 | Sim |
| PATCH  | `/projects/{project_id}/tasks/{task_id}/status`            | Atualiza somente o status da tarefa (responsáveis pela tarefa)          | Sim |
| DELETE | `/projects/{project_id}/tasks/{task_id}`                   | Remove uma tarefa (apenas o dono do projeto)                            | Sim |

## Autor

Desenvolvido por Bruno, como parte de um portfólio de transição de carreira para desenvolvimento back-end.