#!/usr/bin/env python3
"""Gera o site estático da AirLocker Recife em ./dist

Uso: python build.py
Artigos do blog: arquivos .md em content/posts/ com cabeçalho:
---
title: Título do artigo
description: Resumo de até ~155 caracteres (aparece no Google)
date: 2026-12-28
slug: titulo-do-artigo
---
"""
import html, json, re, shutil, datetime
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
DIST = ROOT / "dist"

# ---------------- Configuração ----------------
SITE = {
    "nome": "AirLocker Recife",
    "url": "https://recifelocker.com.br",
    "razao": "Recife Locker Ltda",
    "email": "contato@recifelocker.com.br",
    # Link do WhatsApp comercial. Se WHATS_NUMERO for preenchido (ex.: 5581999999999),
    # o formulário abre o WhatsApp já com a mensagem escrita.
    "whats_link": "https://wa.me/message/V7A2R2MB55IXK1",
    "whats_numero": "5581982325324",
    # Endereço do App da Web do Google Apps Script (planilha "CRM Leads – AirLocker Recife").
    # Medição dos anúncios (preencher quando as contas forem criadas):
    # Google Ads: ID "AW-XXXXXXXXX" e rótulos das conversões (formulário e clique no WhatsApp).
    "gads_id": "AW-18656882934",
    "gads_rotulo_form": "iBqDCJrw5NQdEPbhpcBF",
    "gads_rotulo_whats": "mIwqCJ3w5NQdEPbhpcBF",
    # Meta (Instagram/Facebook): ID numérico do pixel.
    "meta_pixel": "",
    "lead_endpoint": "https://script.google.com/macros/s/AKfycbyiS1_WCYjapUdiDx7sBeEbKFnMFDCdb97A2Jjm5yjoVyx7F5OT-eQRfDqi0mxNjx73/exec",
}
CIDADES = ["Recife", "Jaboatão dos Guararapes", "Olinda", "Paulista", "Camaragibe",
           "Cabo de Santo Agostinho", "Ipojuca", "Abreu e Lima", "São Lourenço da Mata",
           "Igarassu", "Moreno", "Itapissuma", "Ilha de Itamaracá", "Araçoiaba", "Goiana"]

FAQ = [
    ("Preciso comprar o armário inteligente?",
     "Não. O armário é instalado no condomínio em regime de locação, com uma mensalidade. O condomínio não precisa investir na compra do equipamento."),
    ("Como o morador fica sabendo que a encomenda chegou?",
     "Assim que o entregador deposita a encomenda, o morador recebe uma notificação pelo WhatsApp com um código de 4 dígitos. Ele digita o código no tablet do locker e a porta abre."),
    ("O armário recebe entregas do iFood e de aplicativos?",
     "O locker recebe qualquer encomenda que caiba nas portas: compras online, documentos, pacotes de marketplace e entregas de aplicativos. O entregador escolhe o tamanho de porta adequado direto na tela."),
    ("Como os moradores são cadastrados?",
     "O cadastro é feito uma única vez pela equipe da AirLocker Recife, durante a implantação do armário. Depois, pelo sistema de gestão, o síndico, a administradora, o gerente ou a pessoa responsável tem autonomia para atualizar os cadastros — e nossa equipe também pode fazer isso pelo cliente. Há ainda a opção de autocadastro direto no tablet do armário."),
    ("Quais tamanhos de porta existem?",
     "As portas têm 35,5 cm de largura e quatro alturas: PP (8,75 cm) para envelopes e documentos, P (20 cm), M (42,5 cm) e G (87,5 cm) para caixas maiores. A combinação de portas varia conforme o modelo escolhido."),
    ("O morador pode retirar a encomenda a qualquer hora?",
     "Sim. A retirada funciona 24 horas por dia, 7 dias por semana: basta digitar no tablet o código recebido pelo WhatsApp."),
    ("O síndico consegue acompanhar as entregas?",
     "Sim. O painel de gestão mostra as encomendas recebidas, retiradas e pendentes, com o histórico de cada operação registrado para conferência."),
    ("E se o condomínio precisar de mais portas depois?",
     "O sistema é modular: começa com um armário principal, que tem o tablet, e pode ser ampliado com armários auxiliares ao lado dele, conforme o volume de entregas aumenta."),
    ("O que o condomínio precisa ter para instalar?",
     "Um espaço coberto para o armário (cerca de 1,90 m de altura), um ponto de energia e Wi-Fi do condomínio no local, que é por onde o locker se conecta."),
    ("Vocês atendem a minha cidade?",
     "Atendemos condomínios residenciais e empresariais, empresas, coworkings e universidades em toda a Região Metropolitana do Recife e cidades vizinhas, num raio de cerca de 100 km a partir do Recife. Se o seu condomínio fica um pouco além disso, fale com a gente: avaliamos cada caso."),
]

CARROSSEL_JS = r"""<script>
{
  const t=document.getElementById('trilho'), sl=[...t.children], pts=document.getElementById('pontos');
  sl.forEach((_,i)=>{const b=document.createElement('button');b.type='button';b.setAttribute('aria-label','Ir para a foto '+(i+1));b.onclick=()=>ir(i);pts.appendChild(b);});
  const atual=()=>{let m=0,d=1e9;sl.forEach((s,i)=>{const x=Math.abs(s.offsetLeft-sl[0].offsetLeft-t.scrollLeft);if(x<d){d=x;m=i;}});return m;};
  const marca=()=>{const a=atual();[...pts.children].forEach((b,i)=>b.classList.toggle('on',i===a));};
  const ir=i=>{i=(i+sl.length)%sl.length;t.scrollTo({left:sl[i].offsetLeft-sl[0].offsetLeft,behavior:'smooth'});};
  window.carMover=d=>{const a=atual();const fim=t.scrollLeft+t.clientWidth>=t.scrollWidth-4;ir(d>0&&fim?0:a+d);};
  t.addEventListener('scroll',()=>requestAnimationFrame(marca),{passive:true});
  t.addEventListener('keydown',e=>{if(e.key==='ArrowRight'){e.preventDefault();carMover(1);}if(e.key==='ArrowLeft'){e.preventDefault();carMover(-1);}});
  const reduz=matchMedia('(prefers-reduced-motion: reduce)').matches;
  let pausa=false, timer=null;
  const c=document.getElementById('carrossel');
  ['mouseenter','focusin','touchstart'].forEach(ev=>c.addEventListener(ev,()=>pausa=true,{passive:true}));
  ['mouseleave','focusout'].forEach(ev=>c.addEventListener(ev,()=>pausa=false));
  c.addEventListener('touchend',()=>setTimeout(()=>pausa=false,5000),{passive:true});
  if(!reduz) timer=setInterval(()=>{if(!pausa&&!document.hidden) carMover(1);},2000);
  marca();
}
</script>
"""

def wa(msg):
    """Link do WhatsApp com mensagem pronta (precisa do número). Sem número, usa o link curto."""
    from urllib.parse import quote
    n = SITE.get("whats_numero", "")
    return f"https://wa.me/{n}?text={quote(msg)}" if n else SITE["whats_link"]


WHATS_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.2.6 4.4 1.7 6.3L3 29l7.3-1.9c1.8 1 3.8 1.5 5.8 1.5 7 0 12.7-5.6 12.7-12.6S23 3 16 3zm0 23.1c-1.8 0-3.6-.5-5.2-1.4l-.4-.2-4.3 1.1 1.2-4.2-.3-.4c-1-1.6-1.5-3.5-1.5-5.4C5.5 9.9 10.2 5.3 16 5.3s10.5 4.6 10.5 10.3S21.8 26.1 16 26.1zm5.8-7.7c-.3-.2-1.9-.9-2.2-1-.3-.1-.5-.2-.7.2-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.3-.5-2.6-1.6-1-.8-1.6-1.9-1.8-2.2-.2-.3 0-.5.1-.7l.5-.6c.2-.2.2-.3.3-.6.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.8s1.2 3.2 1.4 3.5c.2.2 2.4 3.6 5.8 5 .8.4 1.4.6 1.9.7.8.3 1.6.2 2.2.1.7-.1 1.9-.8 2.2-1.5.3-.7.3-1.4.2-1.5-.1-.2-.3-.3-.6-.4z"/></svg>'

e = html.escape


def layout(title, description, path, body, extra_head=""):
    canonical = SITE["url"] + path
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{e(SITE['nome'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE['url']}/assets/img/og.png">
<meta name="theme-color" content="#07060c">
<link rel="icon" href="/assets/img/favicon.png">
<link rel="preload" href="/assets/fonts/mulish.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css">
{extra_head}
</head>
<body>
<header class="topo">
  <div class="wrap">
    <a class="logo" href="/" aria-label="AirLocker Recife — início"><img src="/assets/img/logo-airlocker-recife-escuro.png" alt="AirLocker Recife" width="128" height="40"></a>
    <button class="menu-btn" aria-label="Abrir menu" onclick="document.querySelector('.menu').classList.toggle('aberto')">☰</button>
    <nav class="menu">
      <a href="/#como-funciona">Como funciona</a>
      <a href="/#modelos">Modelos</a>
      <a href="/area-de-atendimento/">Área de atendimento</a>
      <a href="/perguntas-frequentes/">Dúvidas</a>
      <a href="/blog/">Blog</a>
      <a class="btn btn-whats" href="{wa('Olá! Vim pelo site da AirLocker Recife.')}" target="_blank" rel="noopener">Falar no WhatsApp</a>
    </nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="rodape">
  <div class="wrap">
    <div>
      <img src="/assets/img/logo-airlocker-recife-escuro.png" alt="AirLocker Recife" width="122" height="38">
      <p>Armários inteligentes para receber e retirar encomendas em condomínios da Região Metropolitana do Recife.</p>
    </div>
    <div>
      <h3>Navegação</h3>
      <ul>
        <li><a href="/#como-funciona">Como funciona</a></li>
        <li><a href="/area-de-atendimento/">Área de atendimento</a></li>
        <li><a href="/perguntas-frequentes/">Perguntas frequentes</a></li>
        <li><a href="/blog/">Blog</a></li>
        <li><a href="/politica-de-privacidade/">Política de privacidade</a></li>
      </ul>
    </div>
    <div>
      <h3>Contato</h3>
      <ul>
        <li><a href="{wa('Olá! Vim pelo site da AirLocker Recife.')}" target="_blank" rel="noopener">WhatsApp comercial</a></li>
        <li>Região Metropolitana do Recife – PE</li>
      </ul>
    </div>
    <div class="base">© {datetime.date.today().year} {SITE['razao']} · Franquia AirLocker</div>
  </div>
</footer>
<a class="whats-flutuante" href="{wa('Olá! Vim pelo site da AirLocker Recife.')}" target="_blank" rel="noopener" aria-label="Falar no WhatsApp">{WHATS_SVG}</a>
{medicao_js()}
</body>
</html>"""


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


BUSINESS = {
    "@context": "https://schema.org",
    "@type": "LocalBusiness",
    "name": SITE["nome"],
    "legalName": SITE["razao"],
    "url": SITE["url"],
    "image": SITE["url"] + "/assets/img/locker12.webp",
    "logo": SITE["url"] + "/assets/img/logo-airlocker-recife.png",
    "description": "Locação de armários inteligentes (smart lockers) para condomínios, empresas, coworkings e universidades na Região Metropolitana do Recife.",
    "areaServed": [{"@type": "City", "name": c + ", PE"} for c in CIDADES],
}


def form_cta(titulo="Peça uma proposta para o seu condomínio", texto="Conte rapidinho sobre o condomínio ou a empresa. A nossa equipe entra em contato pelo WhatsApp com a configuração ideal de armários."):
    opts = "".join(f"<option>{e(c)}</option>" for c in CIDADES)
    return f"""
<section class="sec" id="contato"><div class="wrap">
  <div class="cta">
    <div>
      <span class="kicker">Orçamento sem compromisso</span>
      <h2>{e(titulo)}</h2>
      <p>{e(texto)}</p>
      <a class="btn btn-borda" href="{wa('Olá! Vim pelo site da AirLocker Recife.')}" target="_blank" rel="noopener">Prefiro chamar direto no WhatsApp</a>
    </div>
    <form class="form" id="form-orcamento" onsubmit="return enviarLead(event)">
      <label>Seu nome<input id="f-nome" name="nome" required autocomplete="name"></label>
      <label>WhatsApp para contato<input id="f-whatsapp" name="whatsapp" required type="tel" inputmode="tel" autocomplete="tel" placeholder="(81) 9 0000-0000"></label>
      <label>Condomínio ou empresa<input id="f-condominio" name="condominio" required></label>
      <label>Cidade<select id="f-cidade" name="cidade">{opts}<option>Outra</option></select></label>
      <label>Nº aproximado de unidades<input id="f-unidades" name="unidades" inputmode="numeric"></label>
      <label>Você é<select id="f-perfil" name="perfil"><option>Síndico(a)</option><option>Administradora</option><option>Gerente predial</option><option>Conselheiro(a)</option><option>Morador(a)</option><option>Empresa</option><option>Construtora</option></select></label>
      <input name="site" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px">
      <button class="btn btn-whats" type="submit" id="f-botao">Solicitar meu orçamento</button>
      <p class="aviso-lgpd">Ao enviar, você autoriza a AirLocker Recife a entrar em contato sobre o orçamento. Veja a <a href="/politica-de-privacidade/">política de privacidade</a>.</p>
    </form>
    <div class="form form-ok" id="form-ok" hidden>
      <h3>Pedido recebido!</h3>
      <p>Obrigado. Nossa equipe vai falar com você pelo WhatsApp em breve, em horário comercial.</p>
      <a class="btn btn-borda" href="{wa('Olá! Vim pelo site da AirLocker Recife.')}" target="_blank" rel="noopener">Quero adiantar a conversa no WhatsApp</a>
    </div>
  </div>
</div></section>
<script>
function enviarLead(ev){{
  ev.preventDefault();
  var f=ev.target, b=document.getElementById('f-botao');
  var d=new URLSearchParams(new FormData(f)); d.append('pagina', location.pathname); d.append('origem', window.alOrigem?window.alOrigem():'');
  var url="{SITE['lead_endpoint']}";
  b.disabled=true; b.textContent='Enviando...';
  var fim=function(){{ if(window.alLead) alLead('form'); f.hidden=true; document.getElementById('form-ok').hidden=false; }};
  if(!url){{
    var t='Olá! Quero um orçamento de armário inteligente AirLocker.%0ANome: '+encodeURIComponent(f.nome.value)+'%0AWhatsApp: '+encodeURIComponent(f.whatsapp.value)+'%0ACondomínio/empresa: '+encodeURIComponent(f.condominio.value)+'%0ACidade: '+encodeURIComponent(f.cidade.value)+'%0AUnidades: '+encodeURIComponent(f.unidades.value)+'%0ASou: '+encodeURIComponent(f.perfil.value);
    var n="{SITE['whats_numero']}";
    window.open(n ? 'https://wa.me/'+n+'?text='+t : "{SITE['whats_link']}", '_blank');
    fim(); return false;
  }}
  fetch(url,{{method:'POST',mode:'no-cors',body:d}}).then(fim).catch(function(){{
    b.disabled=false; b.textContent='Solicitar meu orçamento';
    alertaErro();
  }});
  return false;
}}
function alertaErro(){{
  var p=document.querySelector('.aviso-lgpd');
  p.innerHTML='Não conseguimos enviar agora. Por favor, chame a gente direto no <a href="{wa('Olá! Vim pelo site da AirLocker Recife.')}" target="_blank" rel="noopener">WhatsApp</a>.';
}}
</script>"""


ORIGEM_JS = r"""<script>
/* Origem do visitante: guarda a primeira origem conhecida por 90 dias e envia junto com o formulário */
(function(){
  try{
    var q=new URLSearchParams(location.search), o='';
    var src=(q.get('utm_source')||'').toLowerCase(), med=(q.get('utm_medium')||'').toLowerCase(), camp=q.get('utm_campaign')||'';
    if(q.get('gclid')||q.get('gbraid')||q.get('wbraid')||(src==='google'&&/cpc|ppc|paid|ads/.test(med))) o='Google Ads';
    else if(q.get('fbclid')&&!src) o='Instagram/Facebook';
    else if(/instagram|facebook|meta|fb|ig/.test(src)) o=/cpc|paid|ads/.test(med)?'Anúncio Instagram/Facebook':'Instagram/Facebook';
    else if(src) o=src;
    if(o&&camp) o+=' – '+camp;
    var guardado=null; try{guardado=JSON.parse(localStorage.getItem('al_origem')||'null')}catch(e){}
    if(guardado&&Date.now()-guardado.t>90*864e5) guardado=null;
    if(!o&&!guardado){
      var r=document.referrer, h='';
      try{h=r?new URL(r).hostname:''}catch(e){}
      if(!h||h.indexOf(location.hostname)>=0) o='Direto';
      else if(/google\./.test(h)) o='Google (orgânico)';
      else if(/bing\.|yahoo\.|duckduckgo/.test(h)) o='Busca (orgânico)';
      else if(/instagram|facebook|fb\./.test(h)) o='Instagram/Facebook';
      else if(/wa\.me|whatsapp/.test(h)) o='WhatsApp';
      else o='Outro site: '+h;
    }
    if(o&&(!guardado||q.toString())) {guardado={o:o,t:Date.now()}; try{localStorage.setItem('al_origem',JSON.stringify(guardado))}catch(e){}}
    window.alOrigem=function(){return (guardado&&guardado.o)||'Direto'};
  }catch(e){window.alOrigem=function(){return ''}}
})();
</script>"""


def medicao_js():
    """Script de origem + (quando configurados) Google Ads e pixel da Meta, com eventos de lead."""
    h = [ORIGEM_JS]
    g, px = SITE.get("gads_id"), SITE.get("meta_pixel")
    if g:
        h.append(f'<script async src="https://www.googletagmanager.com/gtag/js?id={g}"></script>'
                 f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{g}');</script>")
    if px:
        h.append("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
                 "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];"
                 "s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
                 f"fbq('init','{px}');fbq('track','PageView');</script>")
    rf, rw = SITE.get("gads_rotulo_form"), SITE.get("gads_rotulo_whats")
    h.append("<script>window.alLead=function(tipo){try{"
             + (f"if(window.gtag){{var r=tipo==='form'?'{rf}':'{rw}';if(r)gtag('event','conversion',{{send_to:'{g}/'+r}});}}" if g else "")
             + ("if(window.fbq){fbq('track',tipo==='form'?'Lead':'Contact');}" if px else "")
             + "}catch(e){}};"
             "document.addEventListener('click',function(ev){var a=ev.target.closest&&ev.target.closest('a[href*=\"wa.me\"]');if(a)window.alLead('whats');});</script>")
    return "\n".join(h)


def faq_html(items):
    return '<div class="faq">' + "".join(
        f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items) + "</div>"


def faq_schema(items):
    return jsonld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]})


# ---------------- Artigos ----------------
def load_posts():
    posts = []
    for f in sorted((ROOT / "content" / "posts").glob("*.md")):
        raw = f.read_text(encoding="utf-8")
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
        if not m:
            continue
        meta = {}
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
        if meta.get("draft", "").lower() == "true":
            continue
        meta["slug"] = meta.get("slug") or f.stem
        meta["html"] = markdown.markdown(m.group(2), extensions=["tables", "sane_lists"])
        posts.append(meta)
    posts.sort(key=lambda p: p.get("date", ""), reverse=True)
    return posts


def data_br(iso):
    try:
        d = datetime.date.fromisoformat(iso)
        meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
        return f"{d.day} de {meses[d.month - 1]} de {d.year}"
    except Exception:
        return iso


def post_cards(posts):
    if not posts:
        return '<p class="lead">Em breve, artigos com as principais dúvidas de síndicos e moradores sobre armários inteligentes.</p>'
    return '<div class="posts">' + "".join(
        f'<a class="post-card" href="/blog/{p["slug"]}/"><span class="data">{data_br(p.get("date", ""))}</span>'
        f'<h3>{e(p["title"])}</h3><p>{e(p.get("description", ""))}</p></a>' for p in posts) + "</div>"


# ---------------- Páginas ----------------
MAPA_URL = "https://www.google.com/maps?q=-8.0476,-34.8770&z={z}&output=embed&hl=pt-BR"


def mapa_raio():
    return f"""<div class="mapa">
  <iframe class="mapa-g" src="{MAPA_URL.format(z=8)}" title="Mapa do Recife com raio de 100 km" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
  <iframe class="mapa-p" src="{MAPA_URL.format(z=7)}" title="Mapa do Recife com raio de 100 km" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
  <div class="raio" aria-hidden="true"></div>
  <span class="raio-legenda">Raio de 100 km a partir do Recife</span>
</div>"""


VIDEO_SEC = """
<section class="video-sec" id="video" aria-label="Vídeo: conheça a AirLocker Recife">
  <video id="vid" playsinline muted preload="none" tabindex="-1" aria-label="Vídeo de apresentação da AirLocker Recife, com narração. O texto na tela acompanha a narração."></video>
  <picture class="video-capa"><source media="(max-width:720px)" srcset="/assets/video/capa-celular.webp"><img src="/assets/video/capa.webp" alt="" width="1920" height="816" loading="lazy"></picture>
  <button class="video-play" type="button" id="vid-play" aria-label="Assistir ao vídeo com som"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg></button>
  <div class="video-btns" hidden>
    <button type="button" id="vid-som"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9z"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/></svg><span>Ativar o som</span></button>
    <button type="button" id="vid-pausa" aria-label="Pausar o vídeo"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-pausa" d="M8 5v14M16 5v14"/><path class="i-toca" d="M8 5.5v13l11-6.5z"/></svg></button>
  </div>
</section>"""

VIDEO_JS = r"""<script>
(function(){
  const sec=document.getElementById('video'); if(!sec) return;
  const v=document.getElementById('vid'), capa=document.getElementById('vid-play'), btns=sec.querySelector('.video-btns'), som=document.getElementById('vid-som'), pausa=document.getElementById('vid-pausa'), rotulo=som.querySelector('span');
  const calmo=matchMedia('(prefers-reduced-motion: reduce)').matches||(navigator.connection&&navigator.connection.saveData);
  let pausado=false;
  const arq=()=>matchMedia('(max-width:720px)').matches?'/assets/video/airlocker-recife-celular.mp4':'/assets/video/airlocker-recife.mp4';
  // O Safari só toca vídeo servido em partes (HTTP 206), e a hospedagem responde 200: nele, baixa inteiro e toca da memória.
  const safari='GestureEvent' in window; let baixando=null;
  const inteiro=()=>baixando||(baixando=fetch(arq()).then(r=>{ if(!r.ok) throw 0; return r.blob(); }).then(b=>{ v.src=URL.createObjectURL(new Blob([b],{type:'video/mp4'})); }).catch(()=>{ baixando=null; }));
  const carrega=()=>{ if(v.src) return null; if(safari) return inteiro(); v.src=arq(); return null; };
  // Padrão: com som. O navegador só permite som depois de um toque ou clique na página;
  // se bloquear, começa mudo e liga o som no primeiro toque do visitante.
  let querSom=true;
  const estado=()=>{ v.loop=v.muted; rotulo.textContent=v.muted?'Ativar o som':'Tirar o som'; som.classList.toggle('chama',v.muted&&querSom); };
  const inicia=()=>{ v.muted=!querSom; estado(); const p=v.play(); if(p) p.catch(e=>{ if(e&&e.name==='NotAllowedError'&&!v.muted){ v.muted=true; estado(); v.play().catch(()=>{}); } }); };
  const primeiroToque=ev=>{ if(!querSom||!v.muted||v.paused||!v.src||(ev.target.closest&&ev.target.closest('a,button,input,select,textarea,summary'))) return; v.currentTime=0; inicia(); };
  ['click','keydown'].forEach(n=>document.addEventListener(n,primeiroToque));
  const toca=()=>{ const c=carrega(); if(c) c.then(()=>{ if(v.src&&!pausado) inicia(); }); else inicia(); };
  v.addEventListener('error',()=>{ if(v.src&&!v.src.startsWith('blob:')) inteiro().then(()=>{ if(!pausado) inicia(); }); });
  const comSom=()=>{ querSom=true; pausado=false; if(v.src) try{v.currentTime=0}catch(e){} toca(); };
  v.addEventListener('playing',()=>{ sec.classList.add('tocando'); sec.classList.remove('parado'); btns.hidden=false; pausa.setAttribute('aria-label','Pausar o vídeo'); });
  v.addEventListener('pause',()=>{ sec.classList.add('parado'); pausa.setAttribute('aria-label','Continuar o vídeo'); });
  v.addEventListener('ended',()=>{ sec.classList.remove('tocando'); btns.hidden=true; pausado=true; });
  capa.onclick=comSom;
  som.onclick=()=>{ if(v.muted) comSom(); else { querSom=false; v.muted=true; estado(); } };
  pausa.onclick=()=>{ if(v.paused){ pausado=false; toca(); } else { pausado=true; v.pause(); } };
  if('IntersectionObserver' in window) new IntersectionObserver(es=>es.forEach(x=>{
    if(x.isIntersecting){ if(!pausado&&(!calmo||v.src)) toca(); } else if(!v.paused) v.pause();
  }),{threshold:.35}).observe(sec);
})();
</script>"""

VIDEO_SCHEMA = {"@context": "https://schema.org", "@type": "VideoObject", "name": "Conheça a AirLocker Recife",
    "description": "Quem é a AirLocker Recife e como o armário inteligente organiza as encomendas do condomínio: entrega a qualquer hora, código no WhatsApp, painel para o síndico e locação mensal.",
    "thumbnailUrl": "https://recifelocker.com.br/assets/video/capa.webp", "contentUrl": "https://recifelocker.com.br/assets/video/airlocker-recife.mp4", "uploadDate": "2027-01-01T21:00:00-03:00", "duration": "PT51S"}


def page_home(posts):
    body = f"""
<section class="hero"><div class="wrap">
  <div>
    <span class="kicker">Condomínios e empresas · Região Metropolitana do Recife</span>
    <h1>Armário inteligente para <span class="d">receber encomendas</span> no seu condomínio</h1>
    <p class="lead">A portaria para de guardar pacote. O entregador deposita no locker, o morador recebe um código pelo WhatsApp e retira quando quiser — com segurança e sem fila.</p>
    <div class="acoes">
      <a class="btn btn-whats" href="#contato">Quero uma proposta</a>
      <a class="btn btn-borda" href="#como-funciona">Ver como funciona</a>
    </div>
    <div class="selos"><span>Locação mensal, sem compra</span><span>Sistema de gestão</span><span>Manutenção inclusa</span><span>Sistema seguro e rastreável</span><span>Ágil e intuitivo</span><span>Aviso pelo WhatsApp</span><span>Entregas e retiradas 24 horas</span><span>Equipe local</span></div>
  </div>
  <div class="hero-img"><div class="brilho"></div><img class="render" src="/assets/img/locker12.webp" alt="Armário inteligente AirLocker de 12 portas com tablet" width="520" height="975" fetchpriority="high"></div>
</div></section>
{VIDEO_SEC}

<section class="sec"><div class="wrap">
  <span class="kicker">Por que ter um locker</span>
  <h2>O fim do <span class="d">caos de entregas</span> na portaria</h2>
  <div class="grade g3" style="margin-top:28px">
    <div class="card"><div class="ico">1</div><h3>Portaria livre</h3><p>Os porteiros deixam de receber, guardar e entregar pacotes, e voltam a cuidar do que importa: o acesso e a segurança do prédio.</p></div>
    <div class="card"><div class="ico">2</div><h3>Entregas e retiradas 24 horas</h3><p>O entregador deposita e o morador retira a qualquer hora, 24 horas por dia, 7 dias por semana, com o código de 4 dígitos que recebe pelo WhatsApp.</p></div>
    <div class="card"><div class="ico">3</div><h3>Registro de cada entrega</h3><p>O tablet registra uma foto de cada encomenda depositada. Fim do “o pacote sumiu na portaria”.</p></div>
    <div class="card"><div class="ico">4</div><h3>Sem investimento</h3><p>O condomínio não compra o equipamento: paga uma mensalidade pela locação do armário.</p></div>
    <div class="card"><div class="ico">5</div><h3>Cresce com o condomínio</h3><p>Começa com um armário principal e ganha armários auxiliares conforme o volume de entregas aumenta.</p></div>
    <div class="card"><div class="ico">6</div><h3>Atendimento local</h3><p>Instalação e suporte com equipe na Região Metropolitana do Recife. Armários de fábrica própria da AirLocker, com controle de qualidade em cada etapa.</p></div>
  </div>
</div></section>

<section class="sec sec-claro" id="como-funciona"><div class="wrap">
  <span class="kicker">Como funciona</span>
  <h2>Sem dor de cabeça: <span class="d">simples para todos</span></h2>
  <div class="grade g2" style="margin-top:28px">
    <div class="card"><h3>Entrega</h3><ol class="passos">
      <li>Na tela do locker, o entregador toca em <strong>“Entregar”</strong>.</li>
      <li>Seleciona o <strong>tamanho da porta</strong> disponível.</li>
      <li>Informa o <strong>bloco</strong> e a <strong>unidade</strong> e escolhe o morador.</li>
      <li>O tablet registra uma <strong>foto da encomenda</strong>.</li>
      <li>A porta abre, ele deposita e <strong>fecha a porta</strong>.</li>
    </ol></div>
    <div class="card"><h3>Retirada</h3><ol class="passos">
      <li>O morador recebe a notificação pelo <strong>WhatsApp</strong>.</li>
      <li>Com o <strong>código de 4 dígitos</strong> em mãos, vai até o locker.</li>
      <li>Toca em <strong>“Retirar”</strong> e digita o código.</li>
      <li>A porta da encomenda abre.</li>
      <li>Retira a encomenda e <strong>fecha a porta</strong>.</li>
    </ol></div>
  </div>
  <div class="card cadastro" style="margin-top:22px">
    <h3>Cadastro dos moradores</h3>
    <p>O cadastro é feito <strong>uma única vez pela nossa equipe, durante a implantação do armário</strong>. Depois, pelo sistema de gestão, o síndico, a administradora, o gerente ou a pessoa responsável tem autonomia para atualizar os cadastros sempre que precisar — e a equipe da AirLocker Recife também pode fazer isso pelo cliente. Há ainda a opção de <strong>autocadastro direto no tablet</strong> do armário.</p>
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <span class="kicker">Gestão e segurança</span>
  <h2>Mais <span class="d">controle</span> para a gestão. Mais <span class="d">tranquilidade</span> para todos.</h2>
  <div class="grade g3" style="margin-top:28px">
    <div class="card"><div class="ico" style="--c:#65E3D9"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/></svg></div><h3>Painel de gestão</h3><p>Acompanhe encomendas recebidas, retiradas e pendentes em tempo real, sem planilha nem caderno de portaria.</p></div>
    <div class="card"><div class="ico" style="--c:#DA349F"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 3v2h6V3"/><path d="m9 13 2 2 4-4"/></svg></div><h3>Rastreabilidade completa</h3><p>Cada entrega e cada retirada fica registrada, com foto da encomenda, para auditoria e conferência.</p></div>
    <div class="card"><div class="ico" style="--c:#B67CFF"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/><circle cx="12" cy="16" r="1.3"/></svg></div><h3>Acesso individual</h3><p>Cada morador acessa só as próprias encomendas, com o código que recebe no WhatsApp.</p></div>
    <div class="card"><div class="ico" style="--c:#4FA3FF"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 4 6v6c0 4.5 3.4 8.3 8 9 4.6-.7 8-4.5 8-9V6l-8-3z"/><path d="m9 12 2 2 4-4"/></svg></div><h3>Dados protegidos</h3><p>Processos em conformidade com a LGPD e servidores em nuvem certificados, com monitoramento contínuo.</p></div>
    <div class="card"><div class="ico" style="--c:#3FD0FF"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3c3 4 6 7.5 6 11a6 6 0 0 1-12 0c0-3.5 3-7 6-11z"/></svg></div><h3>Feito para o clima do Recife</h3><p>Armários fabricados em polímero, resistente à umidade e pensado para diferentes ambientes e condições climáticas.</p></div>
    <div class="card"><div class="ico" style="--c:#7EE08A"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19c0-8 6-13 15-14-1 9-6 15-14 15"/><path d="M5 19c3-4 6-7 10-9"/></svg></div><h3>Material sustentável</h3><p>Polímero reciclável e produção própria da AirLocker, com hardware e software desenvolvidos pela marca.</p></div>
  </div>
</div></section>

<section class="sec sec-claro"><div class="wrap">
  <span class="kicker">Para quem</span>
  <h2>Onde o armário inteligente <span class="d">faz diferença</span></h2>
  <div class="grade g4" style="margin-top:28px">
    <div class="card"><h3>Condomínios</h3><p>Residenciais e empresariais, com portaria presencial ou remota.</p></div>
    <div class="card"><h3>Empresas</h3><p>Correspondências e encomendas dos colaboradores organizadas, sem sobrecarregar a recepção.</p></div>
    <div class="card"><h3>Coworkings</h3><p>Cada membro retira as próprias entregas, no próprio horário.</p></div>
    <div class="card"><h3>Universidades</h3><p>Entregas para alunos e departamentos com registro de cada retirada.</p></div>
  </div>
</div></section>

<section class="sec" id="modelos"><div class="wrap">
  <span class="kicker">Modelos</span>
  <h2>Monte o locker do tamanho da <span class="d">sua necessidade</span></h2>
  <p class="lead">Todo locker começa por um armário principal, que tem o tablet. Ao lado dele entram armários auxiliares para ampliar a quantidade de portas. Os armários têm 1,90 m de altura, 90 cm de largura e 50 cm de profundidade.</p>
  <h3 style="margin-top:30px">Armários principais (com tablet)</h3>
  <div class="grade g4" style="margin-top:14px"><div class="card modelo"><img src="/assets/img/principal-9.webp" alt="Armário principal AirLocker de 9 portas" width="420" height="762" loading="lazy"><h3>Principal 9 portas</h3><p style="margin-bottom:10px">6 P · 2 M · 1 G</p></div><div class="card modelo"><img src="/assets/img/principal-12.webp" alt="Armário principal AirLocker de 12 portas" width="420" height="788" loading="lazy"><h3>Principal 12 portas</h3><p style="margin-bottom:10px">10 P · 2 M</p></div><div class="card modelo"><img src="/assets/img/principal-16.webp" alt="Armário principal AirLocker de 16 portas" width="420" height="754" loading="lazy"><h3>Principal 16 portas</h3><p style="margin-bottom:10px">8 PP · 6 P · 2 M</p></div><div class="card modelo"><img src="/assets/img/dupla-face-7.webp" alt="Armário principal AirLocker dupla face de 7 portas" width="357" height="800" loading="lazy"><h3>Principal dupla face 7 portas</h3><p style="margin-bottom:10px">5 PP · 2 M · só 47 cm de largura</p></div></div>
  <h3 style="margin-top:34px">Armários auxiliares</h3>
  <div class="grade g4" style="margin-top:14px"><div class="card modelo"><img src="/assets/img/auxiliar-10.webp" alt="Armário auxiliar AirLocker de 10 portas" width="420" height="748" loading="lazy"><h3>Auxiliar 10 portas</h3><p style="margin-bottom:10px">6 P · 3 M · 1 G</p></div><div class="card modelo"><img src="/assets/img/auxiliar-13.webp" alt="Armário auxiliar AirLocker de 13 portas" width="420" height="740" loading="lazy"><h3>Auxiliar 13 portas</h3><p style="margin-bottom:10px">10 P · 3 M</p></div><div class="card modelo"><img src="/assets/img/auxiliar-16.webp" alt="Armário auxiliar AirLocker de 16 portas" width="401" height="800" loading="lazy"><h3>Auxiliar 16 portas</h3><p style="margin-bottom:10px">16 P</p></div><div class="card modelo"><img src="/assets/img/auxiliar-17.webp" alt="Armário auxiliar AirLocker de 17 portas" width="420" height="747" loading="lazy"><h3>Auxiliar 17 portas</h3><p style="margin-bottom:10px">8 PP · 6 P · 3 M</p></div></div>
  <div class="card" style="margin-top:26px">
    <h3>Tamanhos de porta</h3>
    <p>Todas as portas têm 35,5 cm de largura. A altura muda conforme o tamanho: <strong>PP</strong> 8,75 cm (envelopes e documentos) · <strong>P</strong> 20 cm · <strong>M</strong> 42,5 cm · <strong>G</strong> 87,5 cm (caixas maiores). A gente indica a combinação certa pelo número de unidades e pelo volume de entregas do seu condomínio ou empresa.</p>
  </div>
</div></section>

<section class="sec sec-claro" id="instalacoes"><div class="wrap">
  <span class="kicker">Instalações reais</span>
  <h2>Armários AirLocker <span class="d">instalados</span></h2>
  <p class="lead">Do hall de entrada à área de serviço: o sistema se adapta ao espaço disponível, com armários lado a lado, em “L” ou em módulos separados.</p>
  <div class="carrossel" id="carrossel" aria-roledescription="carrossel" aria-label="Fotos de armários AirLocker instalados">
    <div class="trilho" id="trilho" tabindex="0"><figure class="slide"><img src="/assets/img/instalacao-recife-1.webp" alt="Armário inteligente AirLocker Recife instalado no corredor de um edifício, com instruções de uso na porta" loading="lazy"></figure><figure class="slide"><img src="/assets/img/instalacao-condominio-1.webp" alt="Conjunto de armários inteligentes AirLocker no hall de um condomínio" loading="lazy"></figure><figure class="slide"><img src="/assets/img/instalacao-condominio-3.webp" alt="Armário principal AirLocker com tablet e armário auxiliar instalados lado a lado" loading="lazy"></figure><figure class="slide"><img src="/assets/img/armario-portas-abertas.webp" alt="Armários AirLocker com as portas abertas mostrando os compartimentos de vários tamanhos" loading="lazy"></figure><figure class="slide"><img src="/assets/img/instalacao-condominio-2.webp" alt="Armários inteligentes AirLocker instalados em formato de L no térreo de um condomínio" loading="lazy"></figure><figure class="slide"><img src="/assets/img/principal-e-auxiliar.webp" alt="Armário principal AirLocker com tablet ao lado de um armário auxiliar" loading="lazy"></figure><figure class="slide"><img src="/assets/img/instalacao-empresa-1.webp" alt="Armário inteligente AirLocker instalado em corredor de empresa" loading="lazy"></figure><figure class="slide"><img src="/assets/img/instalacao-empresa-2.webp" alt="Armário inteligente AirLocker com tablet ligado" loading="lazy"></figure></div>
    <button class="seta ant" type="button" aria-label="Foto anterior" onclick="carMover(-1)">‹</button>
    <button class="seta prox" type="button" aria-label="Próxima foto" onclick="carMover(1)">›</button>
  </div>
  <div class="pontos" id="pontos"></div>
{CARROSSEL_JS}
{VIDEO_JS}
</div></section>

<section class="sec"><div class="wrap">
  <span class="kicker">Área de atendimento</span>
  <h2>Atendemos toda a <span class="d">Região Metropolitana do Recife</span> e cidades vizinhas</h2>
  <p class="lead">Instalamos e damos suporte a armários inteligentes em condomínios e empresas num raio de cerca de 100 km a partir do Recife.</p>
  {mapa_raio()}
  <p style="margin-top:22px"><a href="/area-de-atendimento/">Ver detalhes da área de atendimento →</a></p>
</div></section>

<section class="sec sec-claro"><div class="wrap">
  <span class="kicker">Blog</span>
  <h2>Dúvidas de síndicos e moradores</h2>
  {post_cards(posts[:3])}
  {'<p style="margin-top:22px"><a href="/blog/">Ver todos os artigos →</a></p>' if posts else ''}
</div></section>

<section class="sec"><div class="wrap">
  <span class="kicker">Perguntas frequentes</span>
  <h2>O que os condomínios mais perguntam</h2>
  {faq_html(FAQ[:5])}
  <p><a href="/perguntas-frequentes/">Ver todas as perguntas →</a></p>
</div></section>
{form_cta()}
"""
    return layout("Armário inteligente para condomínio em Recife | AirLocker Recife",
                  "Locação de armários inteligentes (smart lockers) para condomínios em Recife e Região Metropolitana. Encomendas com aviso pelo WhatsApp e retirada 24h.",
                  "/", body, jsonld(BUSINESS) + jsonld(VIDEO_SCHEMA) + faq_schema(FAQ[:5]))


def page_area():
    body = f"""
<section class="sec"><div class="wrap">
  <div class="migalha"><a href="/">Início</a> › Área de atendimento</div>
  <h1>Atendemos toda a <span class="d">Região Metropolitana do Recife</span> e cidades vizinhas</h1>
  <p class="lead">A AirLocker Recife instala e dá suporte a armários inteligentes em condomínios residenciais e empresariais, empresas, coworkings e universidades num raio de cerca de 100 km a partir do Recife.</p>
  {mapa_raio()}
</div></section>

<section class="sec"><div class="wrap artigo">
  <h2>Equipe local, perto do seu condomínio</h2>
  <p>Do Recife ao litoral norte e sul, passando pelas cidades do interior próximo, a nossa equipe faz a implantação, o cadastro inicial e a manutenção sem depender de técnicos de outros estados. Isso significa visita técnica rápida e suporte de quem conhece a região.</p>
  <h2>Seu condomínio fica fora do raio?</h2>
  <p>Fale com a gente mesmo assim. Avaliamos cada caso e, se for preciso, indicamos a unidade AirLocker mais próxima.</p>
</div></section>
{form_cta()}
"""
    return layout("Área de atendimento — Recife, Região Metropolitana e cidades vizinhas | AirLocker Recife",
                  "Armários inteligentes para condomínios e empresas em toda a Região Metropolitana do Recife e cidades vizinhas, num raio de 100 km a partir do Recife.",
                  "/area-de-atendimento/", body, jsonld(BUSINESS))


def page_faq():
    body = f"""
<section class="sec"><div class="wrap artigo">
  <div class="migalha"><a href="/">Início</a> › Perguntas frequentes</div>
  <h1>Perguntas frequentes sobre o armário inteligente</h1>
  <p class="lead">Tudo o que síndicos, administradoras e moradores costumam perguntar antes de instalar um locker no condomínio.</p>
  {faq_html(FAQ)}
</div></section>
{form_cta()}
"""
    return layout("Perguntas frequentes sobre armário inteligente para condomínio | AirLocker Recife",
                  "Como funciona o locker, quanto custa, como o morador é avisado, tamanhos de porta e o que o condomínio precisa para instalar.",
                  "/perguntas-frequentes/", body, faq_schema(FAQ))


def page_blog(posts):
    body = f"""
<section class="sec"><div class="wrap">
  <div class="migalha"><a href="/">Início</a> › Blog</div>
  <h1>Blog AirLocker Recife</h1>
  <p class="lead">Artigos práticos sobre encomendas, portaria e armários inteligentes em condomínios da Região Metropolitana do Recife.</p>
  <div style="margin-top:28px">{post_cards(posts)}</div>
</div></section>
"""
    return layout("Blog | AirLocker Recife", "Dúvidas de síndicos e moradores sobre armários inteligentes, encomendas e portaria em condomínios do Recife e região.", "/blog/", body)


def page_post(p, posts):
    outros = [x for x in posts if x["slug"] != p["slug"]][:3]
    art = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p.get("description", ""),
           "datePublished": p.get("date", ""), "dateModified": p.get("updated", p.get("date", "")),
           "author": {"@type": "Organization", "name": SITE["nome"]}, "publisher": {"@type": "Organization", "name": SITE["nome"], "logo": {"@type": "ImageObject", "url": SITE["url"] + "/assets/img/logo-airlocker-recife.png"}},
           "mainEntityOfPage": SITE["url"] + f"/blog/{p['slug']}/"}
    body = f"""
<section class="sec"><div class="wrap"><article class="artigo">
  <div class="migalha"><a href="/">Início</a> › <a href="/blog/">Blog</a></div>
  <h1>{e(p['title'])}</h1>
  <p class="data">{data_br(p.get('date', ''))} · AirLocker Recife</p>
  {p['html']}
  <div class="caixa-cta">
    <h2>Quer um armário inteligente no seu condomínio?</h2>
    <p>A AirLocker Recife atende toda a Região Metropolitana do Recife, em regime de locação mensal. Fale com a gente e receba uma proposta.</p>
    <a class="btn btn-whats" href="{wa('Olá! Vim pelo site da AirLocker Recife.')}" target="_blank" rel="noopener">Pedir proposta pelo WhatsApp</a>
  </div>
</article>
{('<div style="max-width:760px;margin:48px auto 0"><h2>Leia também</h2>' + post_cards(outros) + '</div>') if outros else ''}
</div></section>
"""
    return layout(p["title"] + " | AirLocker Recife", p.get("description", ""), f"/blog/{p['slug']}/", body, jsonld(art))


def page_privacidade():
    body = f"""
<section class="sec"><div class="wrap artigo">
  <h1>Política de privacidade</h1>
  <p>Este site é mantido pela {SITE['razao']}, franquia AirLocker na Região Metropolitana do Recife.</p>
  <h2>Quais dados coletamos</h2>
  <p>Ao pedir um orçamento, coletamos os dados que você preenche no formulário: nome, WhatsApp, condomínio ou empresa, cidade, número aproximado de unidades e perfil.</p>
  <h2>Como usamos</h2>
  <p>Esses dados ficam guardados em um controle interno de acesso restrito da AirLocker Recife e são usados apenas para responder ao seu pedido e elaborar a proposta. Não vendemos nem compartilhamos seus dados com terceiros para fins de marketing.</p>
  <h2>Cookies e medição de anúncios</h2>
  <p>Usamos a tag do Google Ads para saber quando uma visita que veio de um anúncio pede orçamento ou clica no WhatsApp. Ela usa cookies e não envia ao Google os dados que você preenche no formulário. O site também guarda no seu navegador, por até 90 dias, de onde veio a sua visita (por exemplo, Google ou anúncio), para sabermos quais canais trazem pedidos. Você pode apagar os cookies a qualquer momento nas configurações do navegador.</p>
  <h2>Seus direitos (LGPD)</h2>
  <p>Você pode pedir a qualquer momento o acesso, a correção ou a exclusão dos seus dados pelo nosso <a href="{wa('Olá! Vim pelo site da AirLocker Recife.')}" target="_blank" rel="noopener">WhatsApp comercial</a>.</p>
</div></section>
"""
    return layout("Política de privacidade | AirLocker Recife", "Como a AirLocker Recife trata os dados enviados pelo site.", "/politica-de-privacidade/", body)


def page_404():
    body = """<section class="sec"><div class="wrap artigo"><h1>Página não encontrada</h1><p>O endereço que você procurou não existe ou mudou de lugar.</p><p><a class="btn btn-roxo" href="/">Voltar para o início</a></p></div></section>"""
    return layout("Página não encontrada | AirLocker Recife", "Página não encontrada.", "/404", body)


def write(path, content):
    out = DIST / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "assets", DIST / "assets")
    posts = load_posts()
    write("index.html", page_home(posts))
    write("area-de-atendimento/index.html", page_area())
    write("perguntas-frequentes/index.html", page_faq())
    write("blog/index.html", page_blog(posts))
    for p in posts:
        write(f"blog/{p['slug']}/index.html", page_post(p, posts))
    write("politica-de-privacidade/index.html", page_privacidade())
    write("404.html", page_404())
    today = datetime.date.today().isoformat()
    urls = ["/", "/area-de-atendimento/", "/perguntas-frequentes/", "/blog/", "/politica-de-privacidade/"]
    items = [(u, today) for u in urls] + [(f"/blog/{p['slug']}/", p.get("updated", p.get("date", today))) for p in posts]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join(f"  <url><loc>{SITE['url']}{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in items) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE['url']}/sitemap.xml\n")
    print(f"OK: {len(posts)} artigo(s) publicados em {DIST}")


if __name__ == "__main__":
    main()
