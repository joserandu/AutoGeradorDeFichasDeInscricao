import time
import json
import os
import requests
from unidecode import unidecode
import config as c


# =========================
# UTILIDADES
# =========================

def normalizar_nome(nome):
    nome = unidecode(nome)
    nome = nome.replace(" ", "_")
    return nome.lower()


def carregar_estado():
    if not os.path.exists(c.ARQUIVO_ESTADO):
        return set()
    with open(c.ARQUIVO_ESTADO, "r", encoding="utf-8") as f:
        return set(json.load(f))


def salvar_estado(processados):
    with open(c.ARQUIVO_ESTADO, "w", encoding="utf-8") as f:
        json.dump(list(processados), f, indent=2)


# =========================
# API EXTERNA
# =========================


def buscar_inscricoes_api():
    # Simulando o tempo de resposta da rede (opcional)
    # time.sleep(0.5)

    # A string bruta que você recebeu/criou
    conteudo_json = """
    {
      "ficha_inscricao": {
        "cabecalho": {
          "data_do_cadastro": "22/02/2025",
          "ra": null,
          "foto_n": null,
          "almoca_no_cursinho": false,
          "alimento": null
        },
        "dados_pessoais": {
          "nome_completo": "Mariane Alves Ferreira Da Silva",
          "data_de_nascimento": "02/02/2008",
          "cpf": "54647104850",
          "rg": "52.829.681-8",
          "estado_civil": null,
          "autoclassificacao_etnica": "Cor Parda",
          "filiacao": {
            "mae": "Rosilene Patrícia da Silva",
            "pai": "Robson Alves Ferreira Da Silva"
          }
        },
        "endereco": {
          "rua": "Rua Amélia Rodrigues",
          "numero": "432",
          "bairro": "Jardim Presidente Dutra",
          "cep": "07172-150",
          "municipio": null
        },
        "contato": {
          "email": "marianeafsilva@outlook.com",
          "telefone": "11 91359-7218"
        },
        "informacoes_academicas": {
          "disponibilidade_estudos": "Tarde - 15h às 18h",
          "interesses": [
            "Português - Gramática",
            "Matemática - Álgebra",
            "Química Orgânica",
            "Mídias (Site)"
          ],
          "objetivo_carreira": {
            "curso": "Biomedicina",
            "instituicoes": ["Unicamp", "USP"]
          }
        }
      }
    }
    """

    # O segredo está aqui: json.loads transforma a STRING em um DICIONÁRIO
    dados = json.loads(conteudo_json)

    return dados


# --- EXEMPLO DE COMO VOCÊ VAI USAR NO RESTO DO CÓDIGO ---

dados_da_api = buscar_inscricoes_api()

# Agora você acessa as chaves normalmente:
nome = dados_da_api["ficha_inscricao"]["dados_pessoais"]["nome_completo"]
email = dados_da_api["ficha_inscricao"]["contato"]["email"]

print(f"Desenvolvendo tela para: {nome} ({email})")

# =========================
# GOOGLE SHEETS (LÓGICA)
# =========================
# Aqui você vai plugar a Google Sheets API depois


def encontrar_proxima_linha_vazia():
    """
    Deve:
    - Ler a aba Cadastro
    - Retornar o próximo número de linha livre
    """
    # EXEMPLO FIXO PARA TESTE
    return 3


def inserir_no_cadastro(aluno):
    linha = encontrar_proxima_linha_vazia()

    valores = [
        aluno["nome"],
        aluno.get("nome_social", ""),
        aluno["mae"],
        aluno["pai"],
        aluno["celular_pai"],
        aluno["email"]
    ]

    print(f"[Sheets] Inserindo aluno na linha {linha}: {aluno['nome']}")

    # sheets.values().update(...) ← você implementa

    return linha


def atualizar_ficha_base(linha):
    print(f"[Sheets] Atualizando ficha base para linha {linha}")

    # sheets.values().update(
    #   range=f"{ABA_FICHA_BASE}!{CELULA_CONTROLE_FICHA}",
    #   body={"values": [[linha]]}
    # )


def duplicar_ficha(nome_aluno):
    nome_aba = f"Ficha_{normalizar_nome(nome_aluno)}"
    print(f"[Sheets] Duplicando ficha para aba {nome_aba}")

    # batchUpdate → duplicateSheet

    aba_id = 999  # ID fictício
    return {
        "nome": nome_aba,
        "id": aba_id
    }


# =========================
# PDF
# =========================

def exportar_pdf(aba, nome_aluno):
    if not os.path.exists(c.PASTA_PDFS):
        os.makedirs(c.PASTA_PDFS)

    nome_arquivo = f"{normalizar_nome(nome_aluno)}.pdf"
    caminho = os.path.join(c.PASTA_PDFS, nome_arquivo)

    print(f"[PDF] Gerando PDF: {caminho}")

    # drive.files().export(
    #   fileId=SPREADSHEET_ID,
    #   mimeType="application/pdf"
    # )

    # salvar bytes no arquivo

    return caminho


# =========================
# PROCESSAMENTO PRINCIPAL
# =========================

def processar_inscricao(aluno, processados):
    aluno_id = str(aluno["id"])

    if aluno_id in processados:
        print(f"[SKIP] Aluno {aluno_id} já processado")
        return

    print(f"[PROCESSANDO] {aluno['nome']}")

    linha = inserir_no_cadastro(aluno)
    atualizar_ficha_base(linha)

    aba_ficha = duplicar_ficha(aluno["nome"])
    exportar_pdf(aba_ficha, aluno["nome"])

    processados.add(aluno_id)
    salvar_estado(processados)

    print(f"[OK] Finalizado {aluno['nome']}\n")


# =========================
# LOOP PRINCIPAL
# =========================

def main():
    print("🚀 InscricaoFlow iniciado")
    processados = carregar_estado()

    while True:
        try:
            inscricoes = buscar_inscricoes_api()

            if not inscricoes:
                print("[INFO] Nenhuma nova inscrição")
                time.sleep(5)
                continue

            for aluno in inscricoes:
                processar_inscricao(aluno, processados)

        except Exception as e:
            print(f"[ERRO] {e}")

        time.sleep(5)


if __name__ == "__main__":
    main()
