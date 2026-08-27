# -*- coding: utf-8 -*-
"""
enviar_notificacoes.py
-----------------------
Varre as pastas dos bancos (no mesmo diretório deste script), identifica os
arquivos de notificação gerados (.pdf / .docx), agrupa por número/ano da
notificação e envia um e-mail por notificação para os destinatários daquele
banco, com cópia para a equipe jurídica.

COMO USAR
---------
1. Coloque este arquivo na MESMA pasta onde estão as pastas dos bancos
   (ex: "BANCO EXEMPLO 1/", "BANCO EXEMPLO 2/", etc).
2. Crie um arquivo ".env" na mesma pasta com:
       EMAIL_REMETENTE=contato@suaempresa.com.br
       EMAIL_SENHA=xxxxxxxxxxxxxxxx   <- senha de APP do Google, não a senha normal
   (veja instruções abaixo do código de como gerar a senha de app)
3. Rode primeiro com DRY_RUN = True (padrão) pra conferir o que seria
   enviado, sem mandar nada de verdade.
4. Depois de conferir, mude DRY_RUN para False e rode de novo pra enviar.

REQUISITOS
----------
pip install python-dotenv
"""

import os
import re
import ssl
import smtplib
import unicodedata
from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv
import time


# ============================================================
# CONFIGURAÇÕES GERAIS — ajuste aqui
# ============================================================

# Modo teste: True = só mostra o que faria, não envia nada de verdade.
# Depois de conferir, mude para False.
DRY_RUN = True

# Pasta onde estão as pastas dos bancos (por padrão, a mesma pasta do script)
BASE_DIR = Path(__file__).parent

# Extensões de arquivo que contam como "notificação" a ser enviada
EXTENSOES_VALIDAS = {".pdf", ".docx"}

# Regex para extrair NÚMERO e ANO da notificação a partir do nome do arquivo.
# Ajuste este padrão conforme o script que gera os arquivos nomeia a saída.
# Exemplos que este padrão cobre: "04-2026", "004_2026", "4/2026"
PADRAO_NUMERO_ANO = re.compile(r"(\d{1,4})[-_/](\d{4})")

# E-mail remetente e servidor SMTP (Google Workspace / Gmail)
SMTP_SERVIDOR = "smtp.gmail.com"
SMTP_PORTA = 587

# Cópia (CC) padrão em todas as notificações
CC_PADRAO = ["juridico@suaempresa.com.br"]

# Assunto padrão (X/202X e BANCO X são substituídos automaticamente)
ASSUNTO_TEMPLATE = (
    "NOTIFICAÇÃO EXTRAJUDICIAL – Nº {numero}/{ano} – {banco} – "
    "DESCUMPRIMENTO AOS TERMOS DO ACORDO COLETIVO"
)

# Corpo padrão do e-mail
CORPO_TEMPLATE = """Prezados, boa tarde.

Encaminhamos, em anexo, a Notificação Extrajudicial nº {numero} de {ano}, referente ao
descumprimento do Acordo Coletivo, bem como dos alinhamentos operacionais
estabelecidos.

Solicitamos, por gentileza, a confirmação do recebimento, bem como, se cabível, o
encaminhamento das providências necessárias no prazo de 10 (dez) dias úteis.

Atenciosamente,
Equipe Jurídica
"""

# ============================================================
# MAPA DE BANCOS: pasta -> destinatários de envio
# (o nome da chave precisa ser IGUAL ao nome da pasta do banco)
# ============================================================

BANCOS = {
    "BANCO EXEMPLO 1": [
        "juridico@bancoexemplo1.com.br",
    ],
    "BANCO EXEMPLO 2": [
        "compliance@bancoexemplo2.com.br",
        "atendimento@bancoexemplo2.com.br",
    ],
    "BANCO EXEMPLO 3": [
        "notificacoes@bancoexemplo3.com.br",
    ],
    # Adicione quantos bancos precisar seguindo o mesmo padrão.
}


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def normalizar(texto: str) -> str:
    """Remove acentos e deixa em maiúsculo, pra comparar nomes de pasta com
    tolerância a diferenças de acentuação (ex: 'ITAÚ' vs 'ITAU')."""
    texto = unicodedata.normalize("NFKD", texto).encode("ASCII", "ignore").decode()
    return texto.strip().upper()


def encontrar_pasta_banco(banco: str) -> Path | None:
    """Procura, dentro de BASE_DIR, uma pasta cujo nome normalizado bata
    com o nome do banco (tolerante a acento/maiúscula)."""
    alvo = normalizar(banco)
    for item in BASE_DIR.iterdir():
        if item.is_dir() and normalizar(item.name) == alvo:
            return item
    return None


def extrair_numero_ano(nome_arquivo: str):
    """Tenta extrair (numero, ano) do nome do arquivo. Retorna None se não achar."""
    m = PADRAO_NUMERO_ANO.search(nome_arquivo)
    if not m:
        return None
    numero, ano = m.groups()
    return numero, ano


def agrupar_arquivos_por_notificacao(pasta: Path):
    """Agrupa os arquivos válidos da pasta por (numero, ano). Arquivos sem
    número/ano identificável entram num grupo 'SEM_IDENTIFICACAO' e são
    avisados, mas não enviados automaticamente."""
    grupos = {}
    sem_identificacao = []
    for arquivo in sorted(pasta.iterdir()):
        if arquivo.suffix.lower() not in EXTENSOES_VALIDAS:
            continue
        chave = extrair_numero_ano(arquivo.name)
        if chave is None:
            sem_identificacao.append(arquivo)
            continue
        grupos.setdefault(chave, []).append(arquivo)
    return grupos, sem_identificacao


def montar_email(remetente: str, banco: str, destinatarios: list, numero: str, ano: str, arquivos: list) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = remetente
    msg["To"] = ", ".join(destinatarios)
    msg["Cc"] = ", ".join(CC_PADRAO)
    msg["Subject"] = ASSUNTO_TEMPLATE.format(numero=numero, ano=ano, banco=banco)
    msg.set_content(CORPO_TEMPLATE.format(numero=numero, ano=ano))

    for arquivo in arquivos:
        with open(arquivo, "rb") as f:
            dados = f.read()
        subtype = "pdf" if arquivo.suffix.lower() == ".pdf" else \
                  "vnd.openxmlformats-officedocument.wordprocessingml.document"
        maintype = "application"
        msg.add_attachment(dados, maintype=maintype, subtype=subtype, filename=arquivo.name)

    return msg


def enviar(smtp: smtplib.SMTP, msg: EmailMessage):
    todos_destinatarios = msg["To"].split(", ") + msg["Cc"].split(", ")
    smtp.send_message(msg, to_addrs=todos_destinatarios)


# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================

def main():
    caminho_env = BASE_DIR / ".env"

    load_dotenv(caminho_env)
    remetente = os.environ.get("EMAIL_REMETENTE")
    senha = os.environ.get("EMAIL_SENHA")

    if not remetente or not senha:
        print("ERRO: defina EMAIL_REMETENTE e EMAIL_SENHA no arquivo .env")
        print("Consulte o .env.example para o formato esperado.")
        return

    smtp = None
    if not DRY_RUN:
        contexto = ssl.create_default_context()
        smtp = smtplib.SMTP(SMTP_SERVIDOR, SMTP_PORTA)
        smtp.starttls(context=contexto)
        smtp.login(remetente, senha)

    total_enviados = 0

    for banco, destinatarios in BANCOS.items():
        pasta = encontrar_pasta_banco(banco)
        if pasta is None:
            print(f"[AVISO] Pasta não encontrada para: {banco}")
            continue

        grupos, sem_identificacao = agrupar_arquivos_por_notificacao(pasta)

        if sem_identificacao:
            nomes = ", ".join(a.name for a in sem_identificacao)
            print(f"[AVISO] {banco}: arquivo(s) sem número/ano identificável, NÃO enviado(s): {nomes}")

        if not grupos:
            continue

        for (numero, ano), arquivos in grupos.items():
            msg = montar_email(remetente, banco, destinatarios, numero, ano, arquivos)
            nomes_arquivos = ", ".join(a.name for a in arquivos)

            if DRY_RUN:
                print(f"\n--- [DRY RUN] {banco} — Nº {numero}/{ano} ---")
                print(f"Para: {msg['To']}")
                print(f"Cc: {msg['Cc']}")
                print(f"Assunto: {msg['Subject']}")
                print(f"Anexos: {nomes_arquivos}")
            else:
                enviar(smtp, msg)
                print(f"[ENVIADO] {banco} — Nº {numero}/{ano} — anexos: {nomes_arquivos}")
                total_enviados += 1
                time.sleep(5)  # espera 5 segundos entre um e-mail e outro

    if smtp:
        smtp.quit()

    if DRY_RUN:
        print("\n>>> Isso foi um DRY RUN. Nada foi enviado de verdade.")
        print(">>> Confira acima se está tudo certo e depois mude DRY_RUN = False.")
    else:
        print(f"\n>>> Concluído. {total_enviados} e-mail(s) enviado(s).")


if __name__ == "__main__":
    main()
