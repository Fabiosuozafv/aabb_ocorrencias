# Guia Detalhado de Deploy no PythonAnywhere para o Sistema AABB

Este guia irá te ajudar a publicar o Sistema de Ocorrências da AABB no PythonAnywhere, uma plataforma gratuita e fácil de usar para aplicações Python. Siga cada passo com atenção.

## Pré-requisitos

*   Uma conta de e-mail válida para criar sua conta no PythonAnywhere.
*   O código do seu projeto `aabb_ocorrencias` (que eu já preparei para você).

## Passo 1: Crie sua Conta no PythonAnywhere

1.  **Abra seu navegador** e vá para o site: [www.pythonanywhere.com](https://www.pythonanywhere.com/)
2.  Na página inicial, procure por um botão ou link que diga **"Pricing & signup"** ou **"Sign up"** e clique nele.
3.  Você verá diferentes planos. Escolha o plano **"Beginner"** (que é o plano gratuito). Clique em **"Create a Beginner account"**.
4.  Preencha o formulário de registro:
    *   **Username:** Escolha um nome de usuário (ex: `aabbclube`). Este será parte da URL do seu site (ex: `aabbclube.pythonanywhere.com`).
    *   **Email:** Digite seu endereço de e-mail.
    *   **Password:** Crie uma senha forte.
    *   **Password (again):** Digite a senha novamente para confirmar.
5.  Leia e aceite os termos de serviço e a política de privacidade.
6.  Clique em **"Register"**.
7.  Você receberá um e-mail de confirmação. Abra seu e-mail e clique no link para **ativar sua conta**.
8.  Após a ativação, você será redirecionado para o **Dashboard** do PythonAnywhere.

## Passo 2: Faça o Upload do seu Projeto para o PythonAnywhere

Agora precisamos transferir o código do sistema `aabb_ocorrencias` para o seu espaço no PythonAnywhere.

1.  No Dashboard do PythonAnywhere, clique na aba **"Files"** (no topo da página).
2.  Você verá uma lista de pastas. Clique na pasta **"mysite"**.
3.  Dentro de `mysite`, clique no botão **"New directory"** (ou "Nova pasta").
4.  Digite `aabb_ocorrencias` como nome da nova pasta e clique em **"OK"**.
5.  Agora você está dentro da pasta `/home/<seu_usuario>/mysite/aabb_ocorrencias`. (Lembre-se de que `<seu_usuario>` é o nome de usuário que você escolheu no Passo 1).
6.  Nesta pasta, você precisará fazer o upload de todos os arquivos e subpastas do seu projeto. Como você não tem acesso direto ao meu ambiente, a maneira mais fácil é:
    *   **Baixar o projeto:** Eu vou compactar o projeto `aabb_ocorrencias` e te enviar para download.
    *   **Fazer Upload:** No PythonAnywhere, dentro da pasta `aabb_ocorrencias`, clique em **"Upload a file"** e selecione o arquivo compactado. Depois de fazer o upload, você precisará descompactá-lo. Se o PythonAnywhere não tiver uma opção de descompactar, você pode abrir um "Bash console" (Passo 3.1) e usar o comando `unzip nome_do_arquivo.zip`.

    **Alternativa (se você tiver um repositório Git):**
    *   Se você tiver o projeto `aabb_ocorrencias` em um repositório Git (GitHub, GitLab, etc.), você pode cloná-lo diretamente.
    *   No Dashboard do PythonAnywhere, vá para a aba **"Consoles"** e abra um **"Bash console"**.
    *   No console, digite:
        ```bash
        cd /home/<seu_usuario>/mysite
        git clone <URL_DO_SEU_REPOSITORIO> aabb_ocorrencias
        ```
        Substitua `<URL_DO_SEU_REPOSITORIO>` pela URL do seu repositório Git.

    **Verificação:** Após o upload ou clone, você deve ver as pastas `src`, `static`, `templates`, `requirements.txt`, etc., dentro de `/home/<seu_usuario>/mysite/aabb_ocorrencias` na aba "Files".

## Passo 3: Configure o Ambiente Virtual e Instale as Dependências

1.  No Dashboard do PythonAnywhere, clique na aba **"Web"**.
2.  Clique no botão **"Add a new web app"**.
3.  Na próxima tela, clique em **"Next"** (para o domínio padrão `seu_usuario.pythonanywhere.com`).
4.  Escolha a **versão do Python**. Recomendo **"Flask"** e depois a versão mais recente do Python 3 disponível (ex: **"Python 3.9"** ou **"Python 3.10"**).
5.  A aplicação será criada. Agora, na página de configuração da sua Web App, procure pela seção **"Virtualenv"**.
6.  Clique no link **"Enter path to a virtualenv, or create a new one"**.
7.  Clique em **"Create a new virtualenv"** e aceite o caminho padrão (ex: `/home/<seu_usuario>/.virtualenvs/aabb_ocorrencias`). Clique em **"OK"**.
8.  Após a criação do virtualenv, você verá um link para abrir um **"Bash console"** para este ambiente virtual. Clique nele.
9.  No console que se abriu, você estará no ambiente virtual. Agora, navegue até a pasta do seu projeto:
    ```bash
    cd /home/<seu_usuario>/mysite/aabb_ocorrencias
    ```
10. Instale todas as dependências do projeto:
    ```bash
    pip install -r requirements.txt
    ```
    Aguarde a instalação de todas as bibliotecas. Pode levar alguns minutos.

## Passo 4: Configure o Arquivo WSGI da Web App

O arquivo WSGI (Web Server Gateway Interface) é o que o PythonAnywhere usa para saber como rodar sua aplicação Flask.

1.  Volte para a aba **"Web"** no PythonAnywhere.
2.  Na seção **"Code"**, procure por **"WSGI configuration file"**.
3.  Clique no link que mostra o caminho do arquivo (ex: `/var/www/seu_usuario_pythonanywhere_com_wsgi.py`). Isso abrirá um editor de texto.
4.  **Apague TODO o conteúdo** que está nesse arquivo.
5.  **Cole o seguinte código** no lugar. **Lembre-se de substituir `<seu_usuario>` pelo seu nome de usuário real do PythonAnywhere** nas duas linhas `path = ...` e `src_path = ...`:

    ```python
    # Este arquivo é usado para configurar a aplicação Flask no PythonAnywhere.
    # Ele importa a aplicação Flask do seu arquivo principal.

    # +++++++++++ FLASK +++++++++++
    # Flask-specific configuration

    import sys

    # O caminho para o seu projeto no PythonAnywhere
    # Substitua <seu_usuario> pelo seu nome de usuário no PythonAnywhere
    path = ‘/home/<seu_usuario>/mysite/aabb_ocorrencias’
    if path not in sys.path:
        sys.path.append(path)

    # O caminho para o diretório src da sua aplicação
    src_path = ‘/home/<seu_usuario>/mysite/aabb_ocorrencias/src’
    if src_path not in sys.path:
        sys.path.append(src_path)

    # Importa a aplicação Flask
    from main import app as application  # noqa
    ```
6.  Clique no botão **"Save"** (Salvar) no canto superior direito do editor.

## Passo 5: Inicialize o Banco de Dados (SQLite)

Como o sistema usa SQLite, o banco de dados é um arquivo (`app.db`). Precisamos garantir que ele seja criado com a estrutura correta.

1.  Abra um **"Bash console"** (pode ser o mesmo que você usou para instalar as dependências, ou um novo).
2.  Navegue até a pasta `src` do seu projeto:
    ```bash
    cd /home/<seu_usuario>/mysite/aabb_ocorrencias/src
    ```
3.  Execute o script principal do Flask. Isso fará com que o Flask crie o banco de dados e as tabelas, incluindo a nova coluna `is_approved`.
    ```bash
    python main.py
    ```
    Você verá algumas mensagens sobre o servidor Flask. Pode ignorar o aviso de que é um servidor de desenvolvimento. O importante é que o arquivo `app.db` será criado dentro de `/home/<seu_usuario>/mysite/aabb_ocorrencias/src/database`.
4.  Pressione `CTRL+C` para parar o servidor Flask que você acabou de iniciar no console.

## Passo 6: Crie e Promova o Usuário Administrador (Master)

Como o banco de dados foi recriado, você precisará criar o usuário `admin` novamente e, em seguida, torná-lo master e aprovado manualmente, pois não há um master para aprová-lo ainda.

1.  **Registre o Usuário `admin` via Web:**
    *   Acesse a URL da sua aplicação no PythonAnywhere (ex: `seu_usuario.pythonanywhere.com`).
    *   Clique em **"Registre-se"**.
    *   Preencha:
        *   **Usuário:** `admin`
        *   **Email:** `admin@aabb.com`
        *   **Senha:** `admin123` (ou a que preferir)
    *   Clique em **"Criar Conta"**.
    *   Você verá uma mensagem dizendo que a conta foi criada e está pendente de aprovação.

2.  **Acesse o Console SQLite para Promover o `admin`:**
    *   Abra um **"Bash console"** (se você fechou o anterior, abra um novo).
    *   Navegue até o diretório do banco de dados:
        ```bash
        cd /home/<seu_usuario>/mysite/aabb_ocorrencias/src/database
        ```
    *   Abra o banco de dados `app.db` com o comando `sqlite3`:
        ```bash
        sqlite3 app.db
        ```
    *   No prompt do SQLite (`sqlite>`), execute os seguintes comandos:
        *   **Verifique o ID do usuário `admin`:**
            ```sql
            SELECT id, username, is_master, is_approved FROM user WHERE username = 'admin';
            ```
            Isso deve retornar algo como `1|admin|0|0`. O `id` (neste exemplo, `1`) é o que usaremos.
        *   **Atualize o usuário `admin` para ser master e aprovado:**
            ```sql
            UPDATE user SET is_master = 1, is_approved = 1 WHERE username = 'admin';
            ```
            *(Se o comando acima não funcionar, e você tiver certeza do ID do usuário, pode usar: `UPDATE user SET is_master = 1, is_approved = 1 WHERE id = 1;`)*
        *   **Verifique se a atualização foi bem-sucedida:**
            ```sql
            SELECT id, username, is_master, is_approved FROM user WHERE username = 'admin';
            ```
            Agora, deve retornar algo como `1|admin|1|1`.
        *   **Saia do console SQLite:**
            ```sql
            .quit
            ```

## Passo 7: Recarregue a Web App e Acesse o Sistema

1.  Volte para a aba **"Web"** no PythonAnywhere.
2.  Clique no botão **"Reload <seu_usuario>.pythonanywhere.com"** (o botão verde grande).
3.  Aguarde alguns segundos para a aplicação recarregar.
4.  Acesse a URL da sua aplicação (ex: `seu_usuario.pythonanywhere.com`) no seu navegador.
5.  Agora, você deve conseguir fazer login com o usuário `admin` e a senha `admin123` (ou a que você definiu). Ele terá acesso master e todas as funcionalidades administrativas.

## Parabéns!

Se você seguiu todos os passos, seu Sistema de Ocorrências AABB estará online e funcionando no PythonAnywhere, com todas as funcionalidades e a segurança aprimorada. Agora você pode usar a interface de gerenciamento de usuários para aprovar outros usuários ou promover/rebaixar privilégios.

