"""Verifica os recursos locais do protótipo sem instalar dependências."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.arquivos = []
        self.imagens = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img":
            self.imagens.append(a)
        if tag in ("img", "link", "script"):
            caminho = a.get("src") or a.get("href")
            if caminho and not caminho.startswith(("http:", "https:", "data:")):
                self.arquivos.append(caminho)


class Interface(unittest.TestCase):
    def test_recursos_e_textos_alternativos(self):
        pagina = Pagina()
        pagina.feed((ROOT / "index.html").read_text(encoding="utf-8"))
        self.assertIn("style.css", pagina.arquivos)
        self.assertTrue(pagina.imagens)
        for imagem in pagina.imagens:
            self.assertIn("alt", imagem)
        css = (ROOT / "style.css").read_text(encoding="utf-8")
        for caminho in pagina.arquivos + re.findall(r"url\(([^)]+)\)", css):
            caminho = caminho.strip(" '\"")
            if not caminho.startswith(("http:", "https:", "data:")):
                self.assertTrue((ROOT / caminho).is_file(), caminho)
