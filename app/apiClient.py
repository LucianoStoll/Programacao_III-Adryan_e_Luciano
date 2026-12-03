import requests

class Api:


    def __init__(self):
        self.ApiUrl = "http://127.0.0.1:8000"
        

    def listar(self):

        try:
            response = requests.get(f"{self.ApiUrl}/livros/")
            response.raise_for_status()
            livros = response.json()
            return livros

        except requests.exceptions.RequestException as e:
            print(f"Erro ao listar livros: {e}")
            return 


    def criar(self, dados): #retorna (deu certo?, livro ou msg de erro)

        try:
            response = requests.post(f"{self.ApiUrl}/livros/", json=dados)

        except requests.exceptions.RequestException:
            return False, "Não foi possível conectar com o servidor"

        if response.status_code == 201:
            return True, response.json()

        try: #erro 400 vem com {"erro": ...}
            return False, response.json()["erro"]
        except (ValueError, KeyError):
            return False, f"Erro inesperado ({response.status_code})"

    def excluir():
        pass

    def filtrar():
        pass

    def editar():
        pass