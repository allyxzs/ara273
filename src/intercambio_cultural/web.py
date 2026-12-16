"""Página do ARA 273: mapa de conexões índigo/âmbar, vidro e neon pontual."""
PAGINA = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 273 · Intercâmbio Cultural</title>
<style>
:root{--fundo:#100d2b;--vidro:rgba(38,32,86,.55);--borda:rgba(150,138,255,.28);
--texto:#f3efff;--suave:#b6ade8;--ambar:#ffb224;--indigo:#7c6cff}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:var(--texto);
background:radial-gradient(900px 500px at 85% -10%,#3b2f8f 0,transparent 60%),
radial-gradient(700px 420px at -10% 110%,#5a3a00 0,transparent 55%),var(--fundo);min-height:100vh}
header{display:flex;justify-content:space-between;align-items:center;padding:22px 34px;flex-wrap:wrap;gap:14px}
h1{margin:0;font-size:30px;letter-spacing:-.5px}h1 span{color:var(--ambar)}
.sub{color:var(--suave);margin-top:4px}
nav{display:flex;gap:8px}nav button{background:var(--vidro);color:var(--suave);border:1px solid var(--borda);
padding:9px 18px;border-radius:999px;cursor:pointer;font-size:14px;backdrop-filter:blur(8px)}
nav button.ativo{background:var(--ambar);color:#241a00;font-weight:700;border-color:var(--ambar)}
main{display:grid;grid-template-columns:1.55fr 1fr;gap:20px;padding:6px 34px 34px}
@media(max-width:900px){main{grid-template-columns:1fr}}
.cartao{background:var(--vidro);border:1px solid var(--borda);border-radius:24px;padding:22px;
backdrop-filter:blur(14px);box-shadow:0 18px 50px rgba(0,0,0,.45)}
.numeros{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:20px}
.numero b{font-size:44px;display:block;line-height:1}.numero small{color:var(--suave)}
.numero:nth-child(2) b{color:var(--ambar)}.numero:nth-child(3) b{color:var(--indigo)}
svg{width:100%;height:auto}.arco{stroke:var(--ambar);fill:none;stroke-width:1.6;opacity:.75;
stroke-dasharray:5 6;animation:fluxo 2.4s linear infinite}
@keyframes fluxo{to{stroke-dashoffset:-22}}
.no{fill:#241d5e;stroke:var(--indigo);stroke-width:2}.rotulo{fill:var(--texto);font-size:12px}
.pais{fill:var(--suave);font-size:10px}
.linha{display:flex;justify-content:space-between;gap:10px;padding:11px 0;border-bottom:1px dashed var(--borda)}
.pontos{color:var(--ambar);font-weight:800;font-size:20px}
.pilula{display:inline-block;background:rgba(255,178,36,.14);color:var(--ambar);border:1px solid rgba(255,178,36,.4);
border-radius:999px;padding:2px 10px;font-size:12px;margin:2px 2px 0 0}
textarea{width:100%;min-height:130px;background:rgba(10,8,32,.7);color:var(--texto);
border:1px solid var(--borda);border-radius:16px;padding:12px;font-family:ui-monospace,monospace;font-size:12px}
button.acao{background:linear-gradient(90deg,var(--ambar),#ff8a3d);color:#241a00;border:0;font-weight:800;
padding:12px 22px;border-radius:999px;cursor:pointer;margin-top:12px}
pre{white-space:pre-wrap;color:var(--suave);font-size:12px;max-height:300px;overflow:auto}
.rodape{color:var(--suave);padding:0 34px 26px;font-size:13px}
</style></head><body>
<header><div><h1>ARA 273 · Intercâmbio <span>Cultural</span></h1>
<div class="sub">Conexões entre culturas e países — mapa local, nada sai da máquina.</div></div>
<nav><button class="ativo">Mapa</button><button>Encontros</button><button>Pessoas</button></nav></header>
<main>
<section class="cartao">
<div class="numeros">
<div class="numero"><b id="n-pessoas">8</b><small>pessoas fictícias</small></div>
<div class="numero"><b id="n-paises">8</b><small>países no mapa</small></div>
<div class="numero"><b id="n-conexoes">27</b><small>conexões pontuadas</small></div></div>
<svg id="mapa" viewBox="0 0 640 360" role="img" aria-label="Mapa de conexões entre países"></svg>
<p class="sub">Arcos âmbar = afinidade (interesses, idioma-ponte e troca oferece/busca).
A conexão mais forte da demo: <b>Marina (Brasil) × Yuki (Japão), 95 pontos</b>.</p>
</section>
<section class="cartao"><h2>Encontros sugeridos</h2><div id="encontros"></div>
<h2>Sua lista</h2>
<p class="sub">Cole um JSON <code>{"pessoas":[...]}</code> com nome, país, fuso, idiomas,
interesses, oferece e busca. Segredos em campos livres são mascarados.</p>
<textarea id="entrada">{"pessoas":[{"nome":"Ana","pais":"Brasil","fuso":-3,"idiomas":["português","inglês"],"interesses":["cinema"],"oferece":["aulas de português"],"busca":["conversa em coreano"]},{"nome":"Min-Jun","pais":"Coreia do Sul","fuso":9,"idiomas":["coreano","inglês"],"interesses":["cinema"],"oferece":["conversa em coreano"],"busca":["aulas de português"]}]}</textarea>
<button class="acao" id="conectar">Conectar localmente</button><pre id="saida"></pre></section>
</main>
<p class="rodape">127.0.0.1:2730 · simulação local rotulada · nenhum contato externo é feito pela ferramenta.</p>
<script>
const pos={"Marina":[120,250],"Yuki":[540,90],"Sofia":[300,80],"Diego":[70,150],
"Amina":[345,150],"Lukas":[330,55],"Priya":[470,190],"Tomás":[150,320]};
const pais={"Marina":"Brasil","Yuki":"Japão","Sofia":"Portugal","Diego":"México",
"Amina":"Marrocos","Lukas":"Alemanha","Priya":"Índia","Tomás":"Argentina"};
fetch("/api/demo").then(r=>r.json()).then(d=>{
 document.getElementById("n-conexoes").textContent=d.total_conexoes;
 const svg=document.getElementById("mapa");let h="";
 d.conexoes.slice(0,14).forEach(c=>{const a=pos[c.de],b=pos[c.para];
  const mx=(a[0]+b[0])/2,my=Math.min(a[1],b[1])-55;
  h+=`<path class="arco" d="M${a[0]} ${a[1]} Q${mx} ${my} ${b[0]} ${b[1]}" opacity="${.25+c.pontos/130}"/>`;});
 Object.entries(pos).forEach(([nome,[x,y]])=>{
  h+=`<circle class="no" cx="${x}" cy="${y}" r="17"/><text class="rotulo" x="${x}" y="${y+34}" text-anchor="middle">${nome}</text><text class="pais" x="${x}" y="${y+48}" text-anchor="middle">${pais[nome]}</text>`;});
 svg.innerHTML=h;
 document.getElementById("encontros").innerHTML=d.encontros.map(c=>
  `<div class="linha"><div><b>${c.de} × ${c.para}</b><br><span class="sub">${c.pais_de} × ${c.pais_para} · ${c.encontro_sugerido.utc} UTC</span><br>`+
  c.interesses_comuns.map(i=>`<span class="pilula">${i}</span>`).join("")+
  `</div><div class="pontos">${c.pontos}</div></div>`).join("");
});
document.getElementById("conectar").onclick=async()=>{
 const saida=document.getElementById("saida");
 try{const r=await fetch("/api/conectar",{method:"POST",headers:{"Content-Type":"application/json"},
  body:document.getElementById("entrada").value});
  saida.textContent=JSON.stringify(await r.json(),null,2);}
 catch(e){saida.textContent="erro: "+e;}};
</script></body></html>
"""
