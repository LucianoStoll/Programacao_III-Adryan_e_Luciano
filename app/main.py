import flet as ft
from apiClient import Api

FUNDO = "#192C30"
MENU = "#243F46"
CARD = "#253F46"
DESTAQUE = "#FED36A"
TEXTO = "#CDECEF"
TEXTO_SECUNDARIO = "#A9C1C3"

#se n for numero manda o texto msm, a api q da o erro
def para_numero(texto):
    try:
        return int(texto)
    except ValueError:
        return texto

class Biblioteca:

    def __init__(self, page):

        self.page = page
        self.api = Api()
        self.lista = ft.Row(wrap=True, spacing=20, run_spacing=20)
        self.livro_editando = None #None = livro novo, se tiver id ta editando


        self.titulo = ft.Text(
            "Biblioteca",
            size= 20,
            weight=ft.FontWeight.BOLD,
        )

        self.campo_busca = ft.TextField(
            value="",
            hint_text="Buscar por título, autor, ano...",
            prefix_icon=ft.Icons.SEARCH,
            width=320,
            border=ft.OutlineInputBorder(border_radius=20),
            on_change=self.buscar, # cada vez q digita ela busca
        )

        #formulario
        self.campo_titulo = ft.TextField(label="Título")
        self.campo_autor = ft.TextField(label="Autor")
        self.campo_ano = ft.TextField(label="Ano", keyboard_type=ft.KeyboardType.NUMBER)
        self.campo_paginas = ft.TextField(label="Páginas", keyboard_type=ft.KeyboardType.NUMBER)
        self.campo_disponivel = ft.Switch(label="Disponível", value=True)
        self.texto_erro = ft.Text("", color=ft.Colors.RED_300)
        self.botao_excluir = ft.TextButton( #so aparece quando ta editando
            content=ft.Text("Excluir", color=ft.Colors.RED_300),
            icon=ft.Icon(ft.Icons.DELETE, color=ft.Colors.RED_300),
            on_click=self.excluir_do_formulario,
        )

        self.formulario = ft.AlertDialog(
            
            title=ft.Text("Novo livro"),
            content=ft.Column(
                tight=True,
                width=350,
                controls=[
                    self.campo_titulo,
                    self.campo_autor,
                    self.campo_ano,
                    self.campo_paginas,
                    self.campo_disponivel,
                    self.texto_erro,
                ],
            ),
            actions=[
                self.botao_excluir,
                ft.Row(
                    tight=True,
                    controls=[
                        ft.TextButton(content="Cancelar", on_click=self.fechar_formulario),
                        ft.FilledButton(content="Salvar", on_click=self.salvar_livro),
                    ],
                ),
            ],
        )

    def abrir_formulario(self, e):
        self.livro_editando = None
        self.formulario.title.value = "Novo livro"
        self.campo_titulo.value = ""
        self.campo_autor.value = ""
        self.campo_ano.value = ""
        self.campo_paginas.value = ""
        self.campo_disponivel.value = True
        self.texto_erro.value = ""
        self.botao_excluir.visible = False
        self.formulario.actions_alignment = ft.MainAxisAlignment.END
        self.page.show_dialog(self.formulario)

    def abrir_edicao(self, e):
        livro = e.control.data
        self.livro_editando = livro["id"]
        self.formulario.title.value = "Editar livro"
        self.campo_titulo.value = livro["titulo"]
        self.campo_autor.value = livro["autor"]
        self.campo_ano.value = str(livro["ano"])
        self.campo_paginas.value = str(livro["paginas"])
        self.campo_disponivel.value = livro["disponivel"]
        self.texto_erro.value = ""
        self.botao_excluir.visible = True
        self.botao_excluir.data = livro
        self.formulario.actions_alignment = ft.MainAxisAlignment.SPACE_BETWEEN #excluir na esquerda
        self.page.show_dialog(self.formulario)

    def fechar_formulario(self, e):
        self.page.pop_dialog()

    def excluir_do_formulario(self, e): #fecha o formulario e abre a confirmacao
        self.page.pop_dialog()
        self.confirmar_exclusao(e)

    def salvar_livro(self, e):
        dados = {
            "titulo": self.campo_titulo.value.strip(),
            "autor": self.campo_autor.value.strip(),
            "ano": para_numero(self.campo_ano.value),
            "paginas": para_numero(self.campo_paginas.value),
            "disponivel": self.campo_disponivel.value,
        }

        if self.livro_editando is None:
            sucesso, resposta, status = self.api.criar(dados)
            aviso = "cadastrado"
        else:
            sucesso, resposta, status = self.api.editar(self.livro_editando, dados)
            aviso = "alterado"

        if status == 404: #o livro foi apagado enquanto o formulario estava aberto
            self.page.pop_dialog()
            self.carregar_livros()
            self.lista.update()
            self.mostrar_aviso(resposta)
            return

        if not sucesso: #erro 400 (msg da api) ou servidor 
            self.texto_erro.value = resposta
            self.texto_erro.update()
            return

        self.page.pop_dialog()
        self.carregar_livros()
        self.lista.update()
        self.mostrar_aviso(f'Livro "{resposta["titulo"]}" {aviso}!')

    def confirmar_exclusao(self, e):
        livro = e.control.data

        confirmacao = ft.AlertDialog(
            modal=True,
            title=ft.Text("Excluir livro"),
            content=ft.Text(f'Tem certeza que quer excluir "{livro["titulo"]}"?'),
            actions=[
                ft.TextButton(content="Cancelar", on_click=self.fechar_formulario),
                ft.FilledButton(content="Excluir", bgcolor=ft.Colors.RED_400, data=livro, on_click=self.excluir_livro),
            ],
        )
        self.page.show_dialog(confirmacao)

    def excluir_livro(self, e):
        livro = e.control.data
        self.page.pop_dialog()

        sucesso, resposta, status = self.api.excluir(livro["id"])

        if sucesso:
            self.mostrar_aviso(f'Livro "{livro["titulo"]}"foi excluído!')
        else:
            self.mostrar_aviso(resposta) #404 ja foi excluido ou servidor off

        self.carregar_livros()
        self.lista.update()

    def mostrar_aviso(self, texto):
        self.page.show_dialog(ft.SnackBar(content=ft.Text(texto)))

    def buscar(self, e):
        self.carregar_livros()
        self.lista.update()

    def carregar_livros(self):
        resposta = self.api.listar(self.campo_busca.value.strip())

        self.lista.controls.clear()

        if resposta is None:
            self.lista.controls.append(ft.Text(
                "Não foi possível carregar os livros. Verifique se o servidor(API) está rodando e clique no Home para tentar de novo.",
                color=TEXTO))
            return False

        livros = resposta["Livros"]

        if not livros:
            self.lista.controls.append(ft.Text("Nenhum livro encontrado.", color=TEXTO))
            return True

        for livro in livros:
            self.lista.controls.append(self.criar_card(livro))

        return True

    def criar_card(self, livro):
        if livro["disponivel"]:
            status = ft.Text("Disponivel", color=DESTAQUE, size=11)
        else:
            status = ft.Text("Indisponivel", color=TEXTO_SECUNDARIO, size=11)

        icone_livro = ft.Container(
            content=ft.Icon(ft.Icons.MENU_BOOK, size=50, color=TEXTO_SECUNDARIO),
            width=140,
            height=210,
            bgcolor=CARD,
            border_radius=8,
            alignment=ft.Alignment.CENTER,
        )

        #icone de ... no canto
        icone_com_menu = ft.Stack(
            width=140,
            height=210,
            controls=[
                icone_livro,
                ft.Container(
                    top=6,
                    right=6,
                    padding=2,
                    border_radius=20,
                    bgcolor=ft.Colors.with_opacity(0.6, FUNDO),
                    content=ft.Icon(ft.Icons.MORE_HORIZ, size=18, color=TEXTO),
                ),
            ],
        )

        card = ft.Container(
            width=140,
            bgcolor=FUNDO,
            border_radius=8,
            ink=True,
            data=livro,
            on_click=self.abrir_edicao, #clicou no livro abre pra editar
            content=ft.Column(
                tight=True,
                spacing=2,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    icone_com_menu,
                    ft.Text(livro["titulo"], size=13, weight=ft.FontWeight.BOLD, color=TEXTO,
                            max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                    ft.Text(livro["autor"], size=12, color=TEXTO_SECUNDARIO,
                            max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                    status,
                ],
            ),
        )

        #segurando o clique abre o menu com editar e excluir
        return ft.CupertinoContextMenu(
            enable_haptic_feedback=True,
            content=card,
            actions=[
                ft.CupertinoContextMenuAction(
                    content="Editar",
                    default=True,
                    trailing_icon=ft.Icons.EDIT,
                    data=livro,
                    on_click=self.abrir_edicao,
                ),
                ft.CupertinoContextMenuAction(
                    content="Excluir",
                    destructive=True,
                    trailing_icon=ft.Icons.DELETE,
                    data=livro,
                    on_click=self.confirmar_exclusao,
                ),
            ],
        )



        
    
    def criar_botao_lateral(self, icone, texto, ao_clicar, cor_icone=TEXTO):
        return ft.Container(
            width=90,
            padding=10,
            border_radius=10,
            ink=True,
            on_click=ao_clicar,
            content=ft.Column(
                spacing=4,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(icone, size=28, color=cor_icone),
                    ft.Text(texto, size=12, color=TEXTO, text_align=ft.TextAlign.CENTER),
                ],
            ),
        )

    def ir_para_home(self, e): #limpa a busca e recarrega a lista
        self.campo_busca.value = ""
        self.campo_busca.update()
        carregou = self.carregar_livros()
        self.lista.update()

        if not carregou:
            self.mostrar_aviso("Servidor está desligado ou inacessível")

    def criar_aba_lateral(self):
        return ft.Container(
            width=100,
            bgcolor=MENU,
            border_radius=10,
            padding=5,
            content=ft.Column(
                spacing=15,
                controls=[
                    ft.Icon(
                        ft.Icons.LOCAL_LIBRARY,
                        size=45,
                        color=TEXTO,
                    ),
                    self.criar_botao_lateral(ft.Icons.HOME, "Home", self.ir_para_home),
                    self.criar_botao_lateral(ft.Icons.ADD_CIRCLE, "Adicionar livro", self.abrir_formulario, cor_icone=DESTAQUE),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    def criar_principal(self):
        self.carregar_livros()

        return ft.Container(
            expand=True,
            padding=30,
            content=ft.Column(
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[self.titulo, self.campo_busca],
                    ),
                    self.lista,
                ],
                expand=True,
                scroll=ft.ScrollMode.AUTO,
            ),
        )

    def add_tela(self):
        return ft.Row(
            controls=[
                self.criar_aba_lateral(),
                self.criar_principal(),
            ],
            expand=True,
            spacing=0,
        )

    
def main(page: ft.Page):
    page.title = "Biblioteca"
    page.bgcolor = FUNDO
    page.padding = 0
    page.add(Biblioteca(page).add_tela())

ft.run(main)