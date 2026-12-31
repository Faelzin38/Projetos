# Automação para Deletar Chats do ChatGPT

Script em Python que se conecta a uma instância ativa do Microsoft Edge via CDP (Chrome DevTools Protocol) para automatizar a exclusão de conversas na interface do ChatGPT com base em letras iniciais.

---

## 🛠️ Pré-requisitos

- Python 3.10+ instalado
- Microsoft Edge instalado
- Dependências do projeto instaladas (`playwright`)

---

## 🚀 Passo a Passo de Execução

### 1. Iniciar o Microsoft Edge em Modo de Depuração

Para que o script Python consiga controlar o navegador mantendo seu login e perfil ativos, o Edge deve ser iniciado em uma porta de depuração dedicada (`9222`).

1. Encerre todas as instâncias do Edge em execução (opcional, via Prompt de Comando):
   taskkill /F /IM msedge.exe

2. Abra o Prompt de Comando (CMD) e execute o comando abaixo para criar uma sessão isolada com a porta aberta:
   "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --remote-debugging-port=9222 --user-data-dir="C:\edge_dev"

---

### 2. Validar a Conexão CDP (Etapa Essencial)

1. Na janela do Edge que abriu, digite o seguinte endereço na barra de URL:
   http://127.0.0.1:9222/json/version

2. Confirmação: A página deve exibir um objeto JSON contendo informações técnicas do navegador (ex: Browser, Protocol-Version, webSocketDebuggerUrl). 
   (Se a página exibir ERR_CONNECTION_REFUSED, o Edge não foi iniciado com a flag de porta corretamente).

---

### 3. Preparar o ChatGPT

1. Na mesma janela do Edge aberta, acesse https://chatgpt.com.
2. Faça login na sua conta normalmente.
3. Certifique-se de que a barra lateral com o histórico de chats esteja visível.

---

### 4. Executar o Script

1. Abra o terminal no seu ambiente de desenvolvimento (VS Code) dentro do diretório do projeto.
2. Certifique-se de que o ambiente virtual (venv) está ativo.
3. Execute o script Python:
   python deletar_chats.py
4. Pressione ENTER no terminal quando for solicitado para dar início à varredura e exclusão automática.

---

## ⚙️ Personalização (Filtrar por Outras Letras)

Para alterar a letra inicial dos chats que devem ser apagados, abra o arquivo deletar_chats.py e localize a linha:

if titulo_limpo.upper().startswith("C"):

Substitua a letra "C" pela letra desejada (exemplo para a letra A ou O):

# Para deletar chats iniciando com 'A'
if titulo_limpo.upper().startswith("A"):

# Para deletar chats iniciando com 'O'
if titulo_limpo.upper().startswith("O"):