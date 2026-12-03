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

        return False, self.mensagem_erro(response)

    def editar(self, id, dados):
        try:
            response = requests.put(f"{self.ApiUrl}/livros/{id}/", json=dados)

        except requests.exceptions.RequestException:
            return False, "Não foi possível conectar com o servidor"

        if response.status_code == 200:
            return True, response.json()

        return False, self.mensagem_erro(response)

    def excluir(self, id):
        try:
            response = requests.delete(f"{self.ApiUrl}/livros/{id}/")

        except requests.exceptions.RequestException:
            return False, "Não foi possível conectar com o servidor"

        if response.status_code == 204:
            return True, None

        return False, self.mensagem_erro(response)

    def mensagem_erro(self, response): #erro 400 e 404 vem com {"erro": ...}
        try:
            return response.json()["erro"]
        except (ValueError, KeyError):
            return f"Erro inesperado ({response.status_code})"

    def filtrar():
        pass