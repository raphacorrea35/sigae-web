"""Ponto de entrada usado pela página: mantém os dados no localStorage e atende a interface."""
import json
from datetime import datetime

from sigae.api import API, carregar_exemplo
from sigae.sistema import SistemaSIGAE


class Navegador:
    def __init__(self, ler_dados, salvar_dados, agora_iso):
        self._salvar_dados = salvar_dados
        self._agora_iso = agora_iso
        try:
            sistema = SistemaSIGAE.importar(json.loads(ler_dados()), relogio=self._relogio)
            novo = False
        except (ValueError, KeyError, TypeError):
            sistema = self._novo_sistema()
            carregar_exemplo(sistema)
            novo = True
        self.api = API(sistema, self._novo_sistema)
        if novo:
            self._salvar()

    def _relogio(self):
        return datetime.fromisoformat(self._agora_iso())

    def _novo_sistema(self):
        return SistemaSIGAE(relogio=self._relogio)

    def _salvar(self):
        self._salvar_dados(json.dumps(self.api.s.exportar(), ensure_ascii=False))

    def tratar(self, metodo, caminho, corpo_json, consulta_json):
        status, dados, alterou = self.api.tratar(metodo, caminho, json.loads(corpo_json), json.loads(consulta_json))
        if alterou:
            self._salvar()
        return json.dumps({"status": status, "dados": dados}, ensure_ascii=False)
