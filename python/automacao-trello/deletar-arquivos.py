import os
import requests
from dotenv import load_dotenv

load_dotenv()

# Variáveis carregadas do arquivo .env
API_KEY = os.getenv("API_KEY")
TOKEN = os.getenv("TOKEN")
BOARD_ID = os.getenv("BOARD_ID")

def deletar_cartoes_arquivados():
    # Endpoint para buscar os cartões arquivados do quadro
    url_buscar = f"https://api.trello.com/1/boards/{BOARD_ID}/cards/closed"
    params = {
        "key": API_KEY,
        "token": TOKEN
    }

    resposta = requests.get(url_buscar, params=params)
    
    if resposta.status_code != 200:
        print(f"Erro ao buscar cartões: {resposta.status_code} - {resposta.text}")
        return

    cartoes = resposta.json()
    print(f"Encontrados {len(cartoes)} cartão(ões) arquivado(s).\n")

    # Loop para deletar cada cartão
    for cartao in cartoes:
        card_id = cartao["id"]
        card_name = cartao["name"]
        
        url_deletar = f"https://api.trello.com/1/cards/{card_id}"
        del_resposta = requests.delete(url_deletar, params=params)

        if del_resposta.status_code == 200:
            print(f"✓ Deletado com sucesso: '{card_name}' (ID: {card_id})")
        else:
            print(f"✕ Erro ao deletar '{card_name}': {del_resposta.status_code}")

if __name__ == "__main__":
    deletar_cartoes_arquivados()