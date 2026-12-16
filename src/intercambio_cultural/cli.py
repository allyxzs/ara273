import argparse
import json
import sys
from pathlib import Path

from . import core
from .server import servir

AJUDA = """ARA 273 Intercâmbio Cultural — conexões entre culturas e países.

Uso: ara273 <comando> [opções]

Comandos:
  demo                        demonstração offline (pessoas fictícias)
  conectar ARQUIVO.json       pontua conexões e sugere encontros da sua lista
  grafico [ARQUIVO]           gera assets/grafico.svg (ou o caminho dado)
  serve [--porta N]           interface web em 127.0.0.1:2730
  --version / --help

Tudo local: nenhum contato externo é feito pela ferramenta.
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "version"):
        print(f"ara273 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f"ara273 {comando}")
    try:
        if comando == "demo":
            print(json.dumps(core.demo(), ensure_ascii=False, indent=2))
        elif comando == "conectar":
            p.add_argument("arquivo")
            a = p.parse_args(resto)
            dados = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
            print(json.dumps(core.conectar(dados), ensure_ascii=False, indent=2))
        elif comando == "grafico":
            p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
            a = p.parse_args(resto)
            destino = Path(a.arquivo)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(core.grafico_svg(), encoding="utf-8")
            print(f"gráfico em {destino}")
        elif comando == "serve":
            p.add_argument("--porta", type=int, default=core.PORTA)
            a = p.parse_args(resto)
            servir(a.porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (core.ErroIntercambio, OSError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
