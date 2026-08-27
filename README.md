#  Envio Automático de Notificações Extrajudiciais por E-mail

Script em Python que automatiza o envio de notificações extrajudiciais (PDF/DOCX) por e-mail, agrupando os arquivos por número/ano da notificação e disparando um e-mail por notificação para os destinatários correspondentes, com cópia para a equipe jurídica.

Este projeto é a segunda etapa de um pipeline maior: primeiro as notificações são geradas a partir de uma planilha Excel (modelos em `.docx` convertidos para `.pdf`), depois este script varre as pastas geradas e envia cada notificação para o destinatário certo.

##  Funcionalidades

- 🔎 Varre automaticamente as pastas de cada "banco"/destinatário no diretório do script
- 🧩 Agrupa arquivos por número e ano da notificação (ex: `04-2026`, `004_2026`, `4/2026`)
- 📎 Anexa todos os arquivos (`.pdf` / `.docx`) de uma mesma notificação em um único e-mail
- 📬 Envia com cópia (CC) padrão para toda notificação
- 🧪 Modo `DRY_RUN`: simula todo o envio (mostra destinatários, assunto e anexos) sem disparar nenhum e-mail de verdade
- ⏱️ Intervalo de segurança entre envios para evitar bloqueios do provedor de e-mail

##  Estrutura esperada de pastas

```
seu-projeto/
├── enviar_notificacoes.py
├── .env                     # criado por você, com suas credenciais (não versionado)
├── .env.example
├── BANCO EXEMPLO 1/
│   ├── 001_2026_notificacao.pdf
│   └── 002_2026_notificacao.pdf
├── BANCO EXEMPLO 2/
│   └── 003_2026_notificacao.pdf
└── ...
```

O nome de cada pasta precisa corresponder exatamente (sem diferenciar acento/maiúscula) a uma chave no dicionário `BANCOS` dentro do script.

##  Pré-requisitos

- Python 3.10+
- Uma conta Google Workspace/Gmail com **senha de app** (não a senha normal da conta)

Instale a dependência:

```bash
pip install python-dotenv
```

##  Como usar

1. **Clone o repositório**

   ```bash
   git clone https://github.com/reginaldoa/nome-do-repositorio.git
   cd nome-do-repositorio
   ```

2. **Configure as credenciais**

   Copie o arquivo de exemplo e preencha com seus dados:

   ```bash
   cp .env.example .env
   ```

   Edite o `.env`:

   ```
   EMAIL_REMETENTE=contato@suaempresa.com.br
   EMAIL_SENHA=sua_senha_de_app_do_google
   ```

   >  **Como gerar uma senha de app do Google:**
   > 1. Ative a verificação em duas etapas na sua conta Google.
   > 2. Acesse [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).
   > 3. Gere uma senha para "E-mail" / "Outro (nome personalizado)".
   > 4. Use essa senha gerada no campo `EMAIL_SENHA` — nunca a senha normal da conta.

3. **Ajuste o dicionário `BANCOS`** no topo do script com os nomes das pastas e os e-mails de destino reais de cada uma.

4. **Rode primeiro em modo teste** (`DRY_RUN = True`, padrão) para conferir o que seria enviado:

   ```bash
   python enviar_notificacoes.py
   ```

5. **Quando estiver tudo certo**, mude `DRY_RUN` para `False` no topo do script e rode novamente para enviar de verdade.

##  Segurança

- O arquivo `.env` com as credenciais reais **nunca** deve ser commitado — ele já está no `.gitignore`.
- Os e-mails e nomes de bancos neste repositório são **fictícios**, usados apenas como exemplo de configuração.
- Recomenda-se usar uma senha de app dedicada (revogável a qualquer momento) em vez da senha principal da conta de e-mail.

##  Licença

Distribuído sob a licença MIT. Sinta-se à vontade para adaptar o script às suas necessidades.
