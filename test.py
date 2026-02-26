import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

import time
import json
import os
import requests
# from unidecode import unidecode
# import config as c

# Salvar PDF
from googleapiclient.http import MediaIoBaseUpload
import io

# If modifying these scopes, delete the file token.json.
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]
# The ID and range of a sample spreadsheet.
SAMPLE_SPREADSHEET_ID = "1DhW-eDkaBQoeRV5oSAfjreSfMTUvlcZiZZW6gDhg5Rc"
SAMPLE_RANGE_NAME = "Class Data!A2:E"


# def buscar_inscricoes_api():
#     # Simulando o tempo de resposta da rede (opcional)
#     # time.sleep(0.5)
#
#     # A string bruta que você recebeu/criou
#     conteudo_json = """
#     {
#       "ficha_inscricao": {
#         "cabecalho": {
#           "data_do_cadastro": "22/02/2025",
#           "ra": null,
#           "foto_n": null,
#           "almoca_no_cursinho": false,
#           "alimento": null
#         },
#         "dados_pessoais": {
#           "nome_completo": "Mariane Alves Ferreira Da Silva",
#           "data_de_nascimento": "02/02/2008",
#           "cpf": "54647104850",
#           "rg": "52.829.681-8",
#           "estado_civil": null,
#           "autoclassificacao_etnica": "Cor Parda",
#           "filiacao": {
#             "mae": "Rosilene Patrícia da Silva",
#             "pai": "Robson Alves Ferreira Da Silva"
#           }
#         },
#         "endereco": {
#           "rua": "Rua Amélia Rodrigues",
#           "numero": "432",
#           "bairro": "Jardim Presidente Dutra",
#           "cep": "07172-150",
#           "municipio": null
#         },
#         "contato": {
#           "email": "marianeafsilva@outlook.com",
#           "telefone": "11 91359-7218"
#         },
#         "informacoes_academicas": {
#           "disponibilidade_estudos": "Tarde - 15h às 18h",
#           "interesses": [
#             "Português - Gramática",
#             "Matemática - Álgebra",
#             "Química Orgânica",
#             "Mídias (Site)"
#           ],
#           "objetivo_carreira": {
#             "curso": "Biomedicina",
#             "instituicoes": ["Unicamp", "USP"]
#           }
#         }
#       }
#     }
#     """
#
#     # O segredo está aqui: json.loads transforma a STRING em um DICIONÁRIO
#     dados = json.loads(conteudo_json)
#
#     return dados


def salvar_formulario(creds, spreadsheet_id, nome_aba, nome_arquivo, pasta_drive_id):

    drive_service = build("drive", "v3", credentials=creds)
    sheets_service = build("sheets", "v4", credentials=creds)

    # 🔎 Descobrir o sheetId da aba criada
    spreadsheet = sheets_service.spreadsheets().get(
        spreadsheetId=spreadsheet_id
    ).execute()

    sheet_id = None

    for sheet in spreadsheet["sheets"]:
        if sheet["properties"]["title"] == nome_aba:
            sheet_id = sheet["properties"]["sheetId"]
            break

    if sheet_id is None:
        raise Exception("Aba não encontrada.")

    # ============================================
    # 📄 EXPORTAR ABA COMO PDF
    # ============================================

    export_url = (
        f"https://docs.google.com/spreadsheets/d/"
        f"{spreadsheet_id}/export?"
        f"format=pdf"
        f"&gid={sheet_id}"
        f"&portrait=true"
        f"&fitw=true"
        f"&sheetnames=false"
        f"&printtitle=false"
        f"&pagenumbers=false"
        f"&gridlines=false"
        f"&fzr=false"
    )

    from google.auth.transport.requests import AuthorizedSession

    authed_session = AuthorizedSession(creds)
    response = authed_session.get(export_url)

    pdf_bytes = io.BytesIO(response.content)

    # ============================================
    # ☁️ ENVIAR PDF PARA O DRIVE
    # ============================================

    file_metadata = {
        "name": f"{nome_arquivo}.pdf",
        "parents": [pasta_drive_id]
    }

    media = MediaIoBaseUpload(
        pdf_bytes,
        mimetype="application/pdf"
    )

    arquivo = drive_service.files().create(
        body=file_metadata,
        media_body=media,
        fields="id"
    ).execute()

    print("PDF salvo no Drive!")


def buscar_inscricoes_api():
    url = "https://fnfybutkvsozbvvacomo.supabase.co/rest/v1/inscricoes_2026"

    headers = {
        "apikey": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZuZnlidXRrdnNvemJ2dmFjb21vIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2MDM4NDgwMCwiZXhwIjoyMDc1OTYwODAwfQ.cMKkCkS8zUTcoQoRYjkYthNZ2DTBWUm5STk-QRBCF5c",
        "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZuZnlidXRrdnNvemJ2dmFjb21vIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2MDM4NDgwMCwiZXhwIjoyMDc1OTYwODAwfQ.cMKkCkS8zUTcoQoRYjkYthNZ2DTBWUm5STk-QRBCF5c",
        "Content-Type": "application/json"
    }

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        dados = response.json()
        print(dados)
        return dados
    else:
        print("Erro:", response.status_code, response.text)


def main():
    """
    Shows basic usage of the Sheets API.
    Prints values from a sample spreadsheet.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    # try:
    #     service = build("sheets", "v4", credentials=creds)
    #
    #     # Call the Sheets API
    #     sheet = service.spreadsheets()
    #     result = (
    #         sheet.values()
    #         .get(spreadsheetId=SAMPLE_SPREADSHEET_ID, range=SAMPLE_RANGE_NAME)
    #         .execute()
    #     )
    #     values = result.get("values", [])
    #
    #     if not values:
    #         print("No data found.")
    #         return print("Name, Major:")
    #
    #     for row in values:
    #         # Print columns A and E, which correspond to indices 0 and 4.
    #         print(f"{row[0]}, {row[4]}")
    # except HttpError as err:
    #     print(err)

    inscricoes = buscar_inscricoes_api()

    for ficha in inscricoes:

        # dados = ficha["dados_pessoais"]
        # endereco = ficha["endereco"]
        # contato = ficha["contato"]
        # academico = ficha["informacoes_academicas"]
        # cabecalho = ficha["cabecalho"]

        linha = [
            ficha.get("nome", ""),
            "",
            "",
            ficha.get("data_nascimento", ""),
            "",
            ficha.get("whatsapp", ""),
            ficha.get("email", ""),
            ficha.get("rua", ""),
            ficha.get("numero", ""),
            ficha.get("bairro", ""),
            ficha.get("cep", ""),
            "",
            "",
            "",
            ficha.get("escola", ""),
            ficha.get("escolaridade", ""),
            ficha.get("origem", ""),
            ficha.get("created_at", ""),
        ]

        try:
            service = build("sheets", "v4", credentials=creds)

            sheet = service.spreadsheets()

            # 1️⃣ Ler toda a coluna T a partir da linha 2
            result = sheet.values().get(
                spreadsheetId=SAMPLE_SPREADSHEET_ID,
                range="'Cadastro'!T2:T"
            ).execute()

            values = result.get("values", [])

            # 2️⃣ Descobrir a próxima linha vazia
            proxima_linha = len(values) + 2  # começa em T2

            # 3️⃣ Montar o range exato
            range_destino = f"'Cadastro'!T{proxima_linha}"

            request = sheet.values().update(
                spreadsheetId=SAMPLE_SPREADSHEET_ID,
                range=range_destino,
                valueInputOption="RAW",
                body={
                    "values": [
                        [linha[0], "", linha[1], linha[2], linha[3], linha[4],
                         linha[5], linha[6], linha[7], linha[8], "", linha[9], linha[10],
                         linha[11], "", "", linha[12], "", "", "", "", "", "", "", linha[13],
                         "", "", "", "", "", "", ""]
                    ]
                }
            )

            response = request.execute()

            print("Texto escrito com sucesso!")

            # =====================================================
            # 🔥 5️⃣ DUPLICAR ABA FichaAssinatura
            # =====================================================

            # Buscar informações da planilha
            spreadsheet = service.spreadsheets().get(
                spreadsheetId=SAMPLE_SPREADSHEET_ID
            ).execute()

            sheets = spreadsheet.get("sheets", [])

            sheet_id_ficha = None

            for s in sheets:
                if s["properties"]["title"] == "FichaAssinatura":
                    sheet_id_ficha = s["properties"]["sheetId"]
                    break

            if sheet_id_ficha is None:
                raise Exception("A aba FichaAssinatura não foi encontrada.")

            # Criar nome único para nova aba
            # novo_nome = f"Ficha_{proxima_linha}"
            novo_nome = linha[0]

            duplicate_request = {
                "requests": [
                    {
                        "duplicateSheet": {
                            "sourceSheetId": sheet_id_ficha,
                            "insertSheetIndex": 0,
                            "newSheetName": novo_nome
                        }
                    }
                ]
            }

            service.spreadsheets().batchUpdate(
                spreadsheetId=SAMPLE_SPREADSHEET_ID,
                body=duplicate_request
            ).execute()

            print(f"Aba duplicada com sucesso: {novo_nome}")

            # =====================================================
            # 📝 6️⃣ Atualizar célula B1 da nova aba
            # =====================================================

            numero_para_b1 = proxima_linha - 1

            sheet.values().update(
                spreadsheetId=SAMPLE_SPREADSHEET_ID,
                range=f"'{novo_nome}'!B1",
                valueInputOption="RAW",
                body={
                    "values": [[numero_para_b1]]
                }
            ).execute()

            print(f"Célula B1 atualizada com valor: {numero_para_b1}")

            time.sleep(1)

            salvar_formulario(
                creds,
                SAMPLE_SPREADSHEET_ID,
                novo_nome,
                linha[0],
                "1wMxHsxclfsMfC3Wmn0Do_V_hAZ4RI0Zo"
            )

        except HttpError as err:
            print(err)


if __name__ == "__main__":
    main()
