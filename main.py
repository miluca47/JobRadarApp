
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
import json
import os
import threading

from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.utils import platform
from kivy.properties import ListProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout

KV = """
<JobRoot>:
    orientation: "vertical"
    padding: "14dp"
    spacing: "10dp"

    canvas.before:
        Color:
            rgba: 0.055, 0.075, 0.12, 1
        Rectangle:
            pos: self.pos
            size: self.size

    Label:
        text: "[b]JOBRADAR[/b]  |  Radar de Oportunidades"
        markup: True
        size_hint_y: None
        height: "45dp"
        font_size: "19sp"
        color: 0.3, 0.85, 0.65, 1

    Label:
        text: root.status
        size_hint_y: None
        height: "30dp"
        color: 0.8, 0.85, 0.9, 1

    TextInput:
        id: pesquisa
        text: "emprego Maputo"
        hint_text: "O que procuras?"
        size_hint_y: None
        height: "48dp"
        multiline: False

    Button:
        text: "PESQUISAR OPORTUNIDADES"
        size_hint_y: None
        height: "52dp"
        background_color: 0.10, 0.65, 0.45, 1
        on_release: root.buscar(pesquisa.text)

    Button:
        text: "VER FAVORITOS"
        size_hint_y: None
        height: "42dp"
        on_release: root.ver_favoritos()

    ScrollView:
        do_scroll_x: False

        GridLayout:
            id: lista
            cols: 1
            spacing: "8dp"
            padding: "0dp", "4dp"
            size_hint_y: None
            height: self.minimum_height

    Button:
        text: "Limpar resultados"
        size_hint_y: None
        height: "40dp"
        on_release: root.limpar()
"""

class JobRoot(BoxLayout):
    status = StringProperty("Pronto para pesquisar")
    favoritos = ListProperty([])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.arquivo = os.path.join(
            App.get_running_app().user_data_dir, "favoritos.json"
        )
        self.carregar_favoritos()

    def carregar_favoritos(self):
        try:
            with open(self.arquivo, "r", encoding="utf-8") as f:
                self.favoritos = json.load(f)
        except Exception:
            self.favoritos = []

    def salvar_favoritos(self):
        try:
            with open(self.arquivo, "w", encoding="utf-8") as f:
                json.dump(self.favoritos, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.status = f"Erro ao guardar: {e}"

    def limpar(self):
        self.ids.lista.clear_widgets()
        self.status = "Resultados limpos"

    def buscar(self, termo):
        if not termo.strip():
            self.status = "Escreve o que procuras."
            return

        self.limpar()
        self.status = "A pesquisar... aguarda"
        threading.Thread(
            target=self.pesquisa_thread,
            args=(termo,),
            daemon=True
        ).start()

     pesquisa_thread(self, termo):
         def pesquisa_thread(self, termo):
        import logging

        def apresentar_resultados(dt):
            try:
                self.mostrar(items, termo)
            except Exception:
                logging.exception(
                    "JOBRADAR: falha ao apresentar resultados"
                )
                self.status = (
                    "Não foi possível apresentar os resultados. "
                    "Tenta novamente."
                )

        try:
            query = urllib.parse.quote(termo)

            url = (
                "https://news.google.com/rss/search?q="
                + query
                + "&hl=pt-PT&gl=MZ&ceid=MZ:pt-PT"
            )

            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            limite = 2 * 1024 * 1024

            with urllib.request.urlopen(
                req,
                timeout=25
            ) as resposta:
                xml = resposta.read(limite + 1)

            if len(xml) > limite:
                raise ValueError(
                    "A resposta da fonte excedeu "
                    "o limite de tamanho."
                )

            raiz = ET.fromstring(xml)

            if (
                raiz.tag != "rss"
                or raiz.find("channel") is None
            ):
                raise ValueError(
                    "A fonte não devolveu um RSS compatível."
                )

            items = []
            vistos = set()

            for item in raiz.findall("./channel/item"):
                titulo = item.findtext(
                    "title", ""
                ).strip()

                link = item.findtext(
                    "link", ""
                ).strip()

                if (
                    titulo
                    and link.startswith(
                        ("https://", "http://")
                    )
                    and link not in vistos
                ):
                    items.append(
                        (titulo[:500], link)
                    )
                    vistos.add(link)

                if len(items) >= 50:
                    break

            Clock.schedule_once(
                apresentar_resultados,
                0
            )

        except Exception as erro:
            logging.exception(
                "JOBRADAR: falha na pesquisa"
            )

            mensagem = (
                "Não foi possível pesquisar "
                f"({type(erro).__name__}): {erro}"
            )

            Clock.schedule_once(
                lambda dt, msg=mensagem: setattr(
                    self,
                    "status",
                    msg
                ),
                0
            )

            with urllib.request.urlopen(req, timeout=25) as r:
                xml = r.read()

            root = ET.fromstring(xml)
            items = []

            for item in root.findall(".//item"):
                title = item.findtext("title", "").strip()
                link = item.findtext("link", "").strip()

                if title and link:
                    items.append((title, link))

            Clock.schedule_once(
                lambda dt: self.mostrar(items, termo), 0
            )

        except Exception as e:
            Clock.schedule_once(
                lambda dt: setattr(self, "status", f"Erro de pesquisa: {e}"),
                0
            )

    def mostrar(self, items, termo):
        self.ids.lista.clear_widgets()

        if not items:
            self.status = "Nenhum resultado encontrado."
            return

        self.status = f"{len(items)} resultados para: {termo}"

        for title, link in items:
            card = BoxLayout(
                orientation="vertical",
                size_hint_y=None,
                height="125dp",
                spacing="5dp",
                padding="8dp"
            )

            from kivy.graphics import Color, RoundedRectangle

            with card.canvas.before:
                Color(0.12, 0.15, 0.21, 1)
                card.bg = RoundedRectangle(
                    pos=card.pos, size=card.size, radius=[12]
                )

            card.bind(pos=lambda obj, pos: setattr(obj.bg, "pos", pos))
            card.bind(size=lambda obj, size: setattr(obj.bg, "size", size))

            lbl = Builder.load_string("""
Label:
    text: app_title
    text_size: self.width, None
    halign: "left"
    valign: "top"
    color: 1, 1, 1, 1
""") if False else None

            from kivy.uix.label import Label
            from kivy.uix.button import Button

            label = Label(
                text=title,
                size_hint_y=0.65,
                halign="left",
                valign="middle",
                color=(1, 1, 1, 1)
            )
            label.bind(size=lambda obj, size: setattr(
                obj, "text_size", size
            ))

            botoes = BoxLayout(size_hint_y=0.35, spacing="5dp")

            abrir = Button(text="ABRIR VAGA")
            abrir.bind(on_release=lambda b, u=link: self.abrir_link(u))

            fav = Button(text="☆ FAVORITO")
            fav.bind(on_release=lambda b, t=title, u=link: self.add_fav(t, u))

            botoes.add_widget(abrir)
            botoes.add_widget(fav)

            card.add_widget(label)
            card.add_widget(botoes)
            self.ids.lista.add_widget(card)

    def abrir_link(self, link):
        import webbrowser
        try:
            webbrowser.open(link)
        except Exception:
            self.status = "Não foi possível abrir o link."

    def add_fav(self, titulo, link):
        if not any(f["link"] == link for f in self.favoritos):
            self.favoritos.append({
                "titulo": titulo,
                "link": link
            })
            self.salvar_favoritos()
            self.status = "Guardado nos favoritos!"

    def ver_favoritos(self):
        self.ids.lista.clear_widgets()
        self.status = f"{len(self.favoritos)} favoritos"

        for item in self.favoritos:
            from kivy.uix.label import Label
            from kivy.uix.button import Button

            card = BoxLayout(
                orientation="vertical",
                size_hint_y=None,
                height="110dp",
                padding="8dp"
            )

            label = Label(
                text=item["titulo"],
                size_hint_y=0.6,
                halign="left",
                valign="middle"
            )
            label.bind(size=lambda obj, size: setattr(
                obj, "text_size", size
            ))

            abrir = Button(
                text="ABRIR OPORTUNIDADE",
                size_hint_y=0.4
            )
            abrir.bind(
                on_release=lambda b, u=item["link"]: self.abrir_link(u)
            )

            card.add_widget(label)
            card.add_widget(abrir)
            self.ids.lista.add_widget(card)


class JobRadarApp(App):
    def build(self):
        Builder.load_string(KV)
        return JobRoot()


if __name__ == "__main__":
    JobRadarApp().run()
