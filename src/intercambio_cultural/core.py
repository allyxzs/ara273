"""Núcleo do ARA 273 — Intercâmbio Cultural.

Conecta pessoas de países diferentes por interesses, idioma-ponte e
troca oferece/busca, e sugere horários de encontro respeitando os
fusos. Tudo local e determinístico: nenhum contato externo é feito;
a ferramenta só organiza a lista que o usuário fornecer.
"""
import re

VERSAO = "1.0.0"
PORTA = 2730
DATA_REFERENCIA = "2026-12-16"

class ErroIntercambio(ValueError):
    pass

_SEGREDO = re.compile(r"(?i)\b(token|senha|password|secret|api[_-]?key|bearer)\b\s*[:=]?\s*\S+")

def mascarar(texto):
    """Mascara segredos que apareçam em campos livres da entrada."""
    if not isinstance(texto, str):
        return texto
    return _SEGREDO.sub(lambda m: m.group(1) + "=••••", texto)

def _lista(valor, campo, nome):
    if valor is None:
        return []
    if not isinstance(valor, list) or not all(isinstance(v, str) for v in valor):
        raise ErroIntercambio(f"{nome}: campo '{campo}' deve ser lista de textos")
    return [v.strip().lower() for v in valor if v.strip()]

def validar_pessoas(dados):
    if isinstance(dados, dict):
        dados = dados.get("pessoas")
    if not isinstance(dados, list) or len(dados) < 2:
        raise ErroIntercambio("informe uma lista 'pessoas' com pelo menos 2 pessoas")
    pessoas, nomes = [], set()
    for i, p in enumerate(dados):
        if not isinstance(p, dict):
            raise ErroIntercambio(f"pessoa {i + 1}: deve ser um objeto JSON")
        nome = str(p.get("nome", "")).strip()
        pais = str(p.get("pais", "")).strip()
        if not nome or not pais:
            raise ErroIntercambio(f"pessoa {i + 1}: 'nome' e 'pais' são obrigatórios")
        if nome.lower() in nomes:
            raise ErroIntercambio(f"nome repetido: {nome}")
        nomes.add(nome.lower())
        fuso = p.get("fuso", 0)
        if not isinstance(fuso, (int, float)) or not -12 <= fuso <= 14:
            raise ErroIntercambio(f"{nome}: 'fuso' deve ser o deslocamento UTC entre -12 e 14")
        pessoas.append({
            "nome": nome, "pais": pais,
            "cidade": str(p.get("cidade", "")).strip(),
            "idiomas": _lista(p.get("idiomas"), "idiomas", nome),
            "interesses": _lista(p.get("interesses"), "interesses", nome),
            "oferece": _lista(p.get("oferece"), "oferece", nome),
            "busca": _lista(p.get("busca"), "busca", nome),
            "fuso": fuso,
            "nota": mascarar(str(p.get("nota", ""))),
        })
    return pessoas

def pontuar(a, b):
    """Pontuação 0–100 de afinidade entre duas pessoas de países distintos."""
    comuns = sorted(set(a["interesses"]) & set(b["interesses"]))
    pontes = sorted(set(a["idiomas"]) & set(b["idiomas"]))
    troca = sorted((set(a["oferece"]) & set(b["busca"])) |
                   (set(b["oferece"]) & set(a["busca"])))
    diferenca_fuso = abs(a["fuso"] - b["fuso"])
    pontos = (len(comuns) * 20 + (25 if pontes else 0) + len(troca) * 15
              + max(0, 10 - diferenca_fuso))
    return min(100, round(pontos)), comuns, pontes, troca, diferenca_fuso

def horario_encontro(a, b):
    """Primeira hora UTC em que ambos estão entre 9h e 21h locais."""
    for hora_utc in range(24):
        la = (hora_utc + a["fuso"]) % 24
        lb = (hora_utc + b["fuso"]) % 24
        if 9 <= la <= 21 and 9 <= lb <= 21:
            fmt = lambda h: f"{int(h):02d}:{int(round((h % 1) * 60)):02d}"
            return {"utc": f"{hora_utc:02d}:00",
                    a["nome"]: fmt(la), b["nome"]: fmt(lb)}
    return None

def conectar(dados):
    pessoas = validar_pessoas(dados)
    conexoes = []
    for i, a in enumerate(pessoas):
        for b in pessoas[i + 1:]:
            if a["pais"].lower() == b["pais"].lower():
                continue
            pontos, comuns, pontes, troca, dif = pontuar(a, b)
            if pontos <= 0:
                continue
            conexoes.append({
                "de": a["nome"], "pais_de": a["pais"],
                "para": b["nome"], "pais_para": b["pais"],
                "pontos": pontos, "interesses_comuns": comuns,
                "idioma_ponte": pontes, "troca": troca,
                "diferenca_fuso_h": dif,
                "encontro_sugerido": horario_encontro(a, b),
            })
    conexoes.sort(key=lambda c: (-c["pontos"], c["de"], c["para"]))
    paises = sorted({p["pais"] for p in pessoas})
    com_conexao = {c["de"] for c in conexoes} | {c["para"] for c in conexoes}
    return {
        "agente": "ara273", "data_referencia": DATA_REFERENCIA,
        "total_pessoas": len(pessoas), "total_paises": len(paises),
        "paises": paises, "total_conexoes": len(conexoes),
        "conexoes": conexoes,
        "encontros": [c for c in conexoes if c["encontro_sugerido"]][:5],
        "sem_conexao": [p["nome"] for p in pessoas if p["nome"] not in com_conexao],
        "notas_mascaradas": {p["nome"]: p["nota"] for p in pessoas if p["nota"]},
        "aviso": "Organização local da sua lista; nenhum contato externo foi feito.",
    }

PESSOAS_DEMO = [
    {"nome": "Marina", "pais": "Brasil", "cidade": "Recife", "fuso": -3,
     "idiomas": ["português", "inglês"], "interesses": ["fotografia", "culinária", "cinema"],
     "oferece": ["aulas de português"], "busca": ["conversa em japonês"]},
    {"nome": "Yuki", "pais": "Japão", "cidade": "Quioto", "fuso": 9,
     "idiomas": ["japonês", "inglês"], "interesses": ["fotografia", "cinema", "jardinagem"],
     "oferece": ["conversa em japonês"], "busca": ["aulas de português"]},
    {"nome": "Sofia", "pais": "Portugal", "cidade": "Porto", "fuso": 0,
     "idiomas": ["português", "espanhol"], "interesses": ["culinária", "literatura"],
     "oferece": ["receitas do porto"], "busca": ["clube de leitura"]},
    {"nome": "Diego", "pais": "México", "cidade": "Oaxaca", "fuso": -6,
     "idiomas": ["espanhol", "inglês"], "interesses": ["culinária", "música", "fotografia"],
     "oferece": ["aulas de espanhol"], "busca": ["receitas do porto"]},
    {"nome": "Amina", "pais": "Marrocos", "cidade": "Fez", "fuso": 1,
     "idiomas": ["árabe", "francês", "inglês"], "interesses": ["literatura", "cinema", "música"],
     "oferece": ["clube de leitura"], "busca": ["aulas de espanhol"]},
    {"nome": "Lukas", "pais": "Alemanha", "cidade": "Freiburg", "fuso": 1,
     "idiomas": ["alemão", "inglês"], "interesses": ["jardinagem", "fotografia"],
     "oferece": ["passeios guiados"], "busca": ["conversa em japonês"]},
    {"nome": "Priya", "pais": "Índia", "cidade": "Pune", "fuso": 5.5,
     "idiomas": ["hindi", "inglês"], "interesses": ["culinária", "cinema", "literatura"],
     "oferece": ["aulas de hindi"], "busca": ["clube de leitura"]},
    {"nome": "Tomás", "pais": "Argentina", "cidade": "Córdoba", "fuso": -3,
     "idiomas": ["espanhol", "português"], "interesses": ["música", "literatura"],
     "oferece": ["aulas de espanhol"], "busca": ["clube de leitura"]},
]

def demo():
    r = conectar({"pessoas": PESSOAS_DEMO})
    r["simulacao_local"] = True
    r["rotulo"] = "simulação local offline com pessoas fictícias"
    return r

def grafico_svg(resultado=None):
    r = resultado or demo()
    topo = r["conexoes"][:6]
    largura, altura = 760, 120 + len(topo) * 52
    linhas = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" rx="18" fill="#171338"/>',
        '<text x="36" y="48" font-family="sans-serif" font-size="24" font-weight="bold" fill="#f5f0ff">ARA 273 · Conexões mais fortes</text>',
        f'<text x="36" y="76" font-family="sans-serif" font-size="14" fill="#b9b0e8">{r["total_conexoes"]} conexões entre {r["total_paises"]} países · simulação local</text>',
    ]
    for i, c in enumerate(topo):
        y = 104 + i * 52
        w = int(c["pontos"] / 100 * 420)
        rotulo = f'{c["de"]} ({c["pais_de"]}) × {c["para"]} ({c["pais_para"]})'
        linhas.append(f'<text x="36" y="{y + 16}" font-family="sans-serif" font-size="14" fill="#e8e2ff">{rotulo}</text>')
        linhas.append(f'<rect x="36" y="{y + 24}" width="420" height="14" rx="7" fill="#2b2560"/>')
        linhas.append(f'<rect x="36" y="{y + 24}" width="{w}" height="14" rx="7" fill="#ffb224"/>')
        linhas.append(f'<text x="{48 + w}" y="{y + 37}" font-family="sans-serif" font-size="14" font-weight="bold" fill="#ffb224">{c["pontos"]}</text>')
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"
