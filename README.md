# ARA 273 — Intercâmbio Cultural

![Demonstração do ARA 273](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo: arcos de conexão entre nós de países">

**Conexões entre culturas e países, desenhadas no seu mapa local.**

O ARA 273 organiza uma lista de pessoas de países diferentes e pontua a
afinidade de cada par: interesses em comum, idioma-ponte, troca
"oferece × busca" (aulas, conversa, clube de leitura…) e proximidade de
fuso. Para as conexões mais fortes, sugere um horário de encontro em que
os dois lados estão acordados (9h–21h locais). É Python só com biblioteca
padrão, local e determinístico: nenhum contato externo é feito.

## O que ele faz

- **Pontuação de afinidade 0–100** — interesse comum vale 20, idioma-ponte
  25, cada troca oferece/busca 15 e fuso próximo até 10.
- **Encontros sugeridos** — primeira hora UTC em que ambos estão entre
  9h e 21h, com o horário local de cada um (inclusive fusos de meia hora).
- **Mapa de conexões** — dashboard índigo/âmbar com arcos animados entre
  os países, cartões de vidro e números grandes.
- **Segredos mascarados** — tokens/senhas que apareçam em campos livres
  da entrada saem como `••••`, nunca por inteiro.
- **Quem ficou sem conexão** — a lista de quem não pontuou com ninguém,
  para você ajustar interesses ou convidar mais gente.

## Demonstração (valores conferidos)

A demo embutida usa 8 pessoas fictícias de 8 países (Brasil, Japão,
Portugal, México, Marrocos, Alemanha, Índia e Argentina):

```console
$ ./bin/ara273 demo
```

Resultado: **27 conexões pontuadas**, ninguém sem conexão. A mais forte é
**Marina (Brasil) × Yuki (Japão), 95 pontos** — cinema e fotografia em
comum, inglês como idioma-ponte e troca dupla (aulas de português ×
conversa em japonês), com encontro sugerido às **00:00 UTC** (21:00 em
Recife, 09:00 em Quioto). Em seguida: Amina × Priya (86) e Yuki × Lukas (82).

![Interface: mapa índigo com arcos âmbar entre países](assets/print.png)

![Gráfico da demo](assets/grafico.svg)

## Como rodar

Pré-requisito: Python 3.10+. Sem dependências externas.

```bash
./bin/ara273 demo                        # simulação local offline
./bin/ara273 conectar exemplo/pessoas.json
./bin/ara273 grafico                     # regenera assets/grafico.svg
./bin/ara273 serve                       # http://127.0.0.1:2730
./bin/ara273 --version
```

O arquivo de entrada é um JSON `{"pessoas": [...]}`; cada pessoa tem
`nome`, `pais`, `cidade`, `fuso` (deslocamento UTC), `idiomas`,
`interesses`, `oferece` e `busca`.

## Interface web

`./bin/ara273 serve` sobe o mapa em **http://127.0.0.1:2730** (somente
localhost): arcos animados entre os países, encontros sugeridos e um
formulário para colar sua lista JSON e conectar na hora.

API JSON local:

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara273", "porta": 2730}` |
| `GET /api/demo` | conexões e encontros da demo (simulação local) |
| `POST /api/conectar` | corpo `{"pessoas": [...]}` → conexões pontuadas e encontros |

## Testes

```bash
make test    # unittest: núcleo, fusos, mascaramento, CLI e servidor
make check   # testes + grafico byte a byte + demo + exemplo
```

## Privacidade

Local e privado por construção: a lista é lida do seu disco ou do
formulário local, a interface escuta só em `127.0.0.1` e a ferramenta não
fala com ninguém — quem faz o primeiro contato é você, pelo canal que
escolher. Sem contas, sem telemetria, sem nuvem.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
