import requests


def buscar_dados_api():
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
    else:
        print("Erro:", response.status_code, response.text)


buscar_dados_api()
