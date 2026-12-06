import requests

class Api:


    def __init__(self):
        self.ApiUrl = "http://127.0.0.1:8000"
        self.timeout = 5 #segundos pro app não travar

    def listar(self, busca=""): #busca vazia = todos os livros

        try:
            response = requests.get(f"{self.ApiUrl}/livros/", params={"busca": busca}, timeout=self.timeout)
            response.raise_for_status()
            livros = response.json()
            return livros

        except requests.exceptions.RequestException as e:
            print(f"Erro ao listar livros: {e}")
            return 


    def criar(self, dados): #retorna (deu certo?, livro ou msg de erro)

        try:
            response = requests.post(f"{self.ApiUrl}/livros/", json=dados, timeout=self.timeout)

        except requests.exceptions.RequestException as e:
            return False, self.mensagem_conexao(e), None

        if response.status_code == 201:
            return True, response.json(), response.status_code

        return False, self.mensagem_erro(response), response.status_code

    def editar(self, id, dados):
        try:
            response = requests.put(f"{self.ApiUrl}/livros/{id}/", json=dados, timeout=self.timeout)

        except requests.exceptions.RequestException as e:
            return False, self.mensagem_conexao(e), None

        if response.status_code == 200:
            return True, response.json(), response.status_code

        return False, self.mensagem_erro(response), response.status_code

    def excluir(self, id):
        try:
            response = requests.delete(f"{self.ApiUrl}/livros/{id}/", timeout=self.timeout)

        except requests.exceptions.RequestException as e:
            return False, self.mensagem_conexao(e), None

        if response.status_code == 204:
            return True, None, response.status_code

        return False, self.mensagem_erro(response), response.status_code

    def mensagem_conexao(self, erro): #servidor desligado ou demorando demais
        if isinstance(erro, requests.exceptions.Timeout):
            return "O servidor demorou demais para responder"
        return "Servidor desligado ou inacessível. Verifique se a API está rodando"

    def mensagem_erro(self, response): #erro 400 vem com {"erro": ...}
        if response.status_code == 404:
            return "Este livro não existe mais"
        try:
            return response.json()["erro"]
        except (ValueError, KeyError):
            return f"Erro inesperado ({response.status_code})"