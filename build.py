#!/usr/bin/env python3
"""Sitio multi-municipio de tierras fiscales: Inicio (comparador), Flujograma, Etapas y Propuesta.
Uso:  python build.py      (solo librería estándar)  ->  public/
Datos de cada municipio: municipios/<id>.py + municipios/<id>_propuesta.md
Para sumar uno nuevo: crear esos dos archivos y agregar el id a MUNICIPIOS.
"""
import json, sys, zipfile, importlib, shutil
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "public"
MUNICIPIOS = ["sao", "sierra_grande"]

CAMPOS = [
    ("norma", "Norma"), ("ambito", "Alcance"), ("sancion", "Sanción y promulgación"),
    ("vias", "Vías de adjudicación"), ("registro", "Registro previo"), ("residencia", "Residencia exigida"),
    ("ingresos", "Ingresos"), ("seleccion", "Criterio de selección"), ("evaluacion", "Órgano evaluador"),
    ("impugnacion", "Impugnaciones"), ("plazo_pago", "Plazo para firmar y pagar"), ("pago", "Forma de pago"),
    ("obra", "Plazos de obra"), ("transferencia", "Transferencia"), ("caducidad", "Caducidad"),
    ("escrituracion", "Escrituración"), ("fondos", "Destino de lo recaudado"),
    ("cupos", "Cupos o prioridades"), ("diferenciacion", "Diferenciación por ingreso"),
]

CRUCES = [
    dict(titulo="Sierra Grande podría tomar de San Antonio Oeste", items=[
        "Plazos de obra con hitos (planos, inicio y final) y convenios de renovación: hoy la norma no los fija.",
        "Caducidad con procedimiento y restitución de mejoras: hoy solo decae por no firmar o pagar a tiempo.",
        "Intransferibilidad hasta la escritura y Certificado de Prioridad para los cambios de titular.",
        "Regulación de la escrituración y del título de propiedad.",
        "Un registro permanente de demanda, para convocar cuando haya parcelas.",
        "Una instancia de impugnación contra listas y exclusiones."]),
    dict(titulo="San Antonio Oeste podría tomar de Sierra Grande", items=[
        "Afectar un porcentaje mínimo de lo recaudado a la infraestructura del propio loteo (hoy va a obras públicas en general, Art. 5).",
        "Sorteo con lista de suplentes por orden de prelación y plazo corto de firma y pago.",
        "Cupo institucional (salud, bomberos, seguridad) con reintegro de los no beneficiados al sorteo general.",
        "Combinar en un mismo loteo venta directa excepcional, licitación de lotes singulares y sorteo para la demanda general.",
        "Opciones de pago simples (contado, 50 % + 2 cuotas, 50 % + 6 cuotas) para quien puede anticipar."]),
    dict(titulo="Vacíos que comparten", items=[
        "Ninguna diferencia el precio ni la financiación por ingreso del grupo familiar de forma graduada.",
        "Ninguna prevé un fondo con cuenta propia y rendición para reciclar lo recaudado en nuevos loteos.",
        "Sierra Grande no regula lo que ocurre después del convenio; San Antonio Oeste sí, pero con recargos fijos que no dependen del subsidio recibido."]),
]

def mermaid(M):
    L = ["flowchart TD"]
    for k, (f, tp, t, a, *_r) in M.STEPS.items():
        lab = f'"{t}<br/><i>{M.ACTORES[a][0]}</i>"'
        L.append(f"  {k}{{{lab}}}" if tp == "d" else f"  {k}[{lab}]")
    for k, s in M.STEPS.items():
        for n, r in s[7]:
            L.append(f"  {k} -->|{r}| {n}" if r else f"  {k} --> {n}")
    for a, (_, c) in M.ACTORES.items():
        L.append(f"  classDef {a} fill:{c}22,stroke:{c},color:#222,stroke-width:2px")
    for k, s in M.STEPS.items():
        L.append(f"  class {k} {s[3]}")
    return "\n".join(L)

# ---------- 5. DOCX mínimo (sin dependencias) ----------
def write_docx(path, title, lines):
    p = lambda t, b=False: ('<w:p><w:r>' + ('<w:rPr><w:b/></w:rPr>' if b else '') +
                            f'<w:t xml:space="preserve">{escape(t)}</w:t></w:r></w:p>')
    body = p(title, True) + "".join(p(x) for x in lines)
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr("word/document.xml", f'<?xml version="1.0" encoding="UTF-8"?><w:document {ns}><w:body>{body}</w:body></w:document>')


import re, html, shutil

def _inl(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<i>\1</i>", t)

def md2html(md):
    """Conversor mínimo de Markdown (títulos, tablas, listas, citas, negrita/cursiva/código)."""
    L, out, toc, i = md.split("\n"), [], [], 0
    while i < len(L):
        s = L[i].rstrip()
        if not s:
            i += 1
        elif s.startswith("#"):
            n = len(s) - len(s.lstrip("#")); txt = s[n:].strip(); i += 1
            if n == 2:
                toc.append((f"sec{len(toc)+1}", re.sub(r"[`*]", "", txt)))
                out.append(f'<h2 id="sec{len(toc)}">{_inl(txt)}</h2>')
            else:
                out.append(f"<h{n}>{_inl(txt)}</h{n}>")
        elif s.strip() == "---":
            out.append("<hr>"); i += 1
        elif s.startswith(">"):
            buf = []
            while i < len(L) and L[i].startswith(">"):
                buf.append(L[i][1:].strip()); i += 1
            out.append("<blockquote>" + _inl(" ".join(buf)) + "</blockquote>")
        elif s.startswith("|"):
            rows = []
            while i < len(L) and L[i].startswith("|"):
                rows.append([c.strip() for c in L[i].strip().strip("|").split("|")]); i += 1
            td = lambda r, t: "<tr>" + "".join(f"<{t}>{_inl(c)}</{t}>" for c in r) + "</tr>"
            out.append('<div class="tb"><table>' + td(rows[0], "th") + "".join(td(r, "td") for r in rows[2:]) + "</table></div>")
        elif re.match(r"(\d+\.|-) ", s):
            tag, items = ("ol" if s[0].isdigit() else "ul"), []
            while i < len(L) and re.match(r"(\d+\.|-) ", L[i]):
                items.append(re.sub(r"^(\d+\.|-) ", "", L[i]).rstrip()); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{_inl(x)}</li>" for x in items) + f"</{tag}>")
        else:
            buf = []
            while i < len(L) and L[i].strip() and not re.match(r"(#|>|\||---|\d+\. |- )", L[i]):
                buf.append(L[i].strip()); i += 1
            if not buf:
                buf.append(s); i += 1
            out.append("<p>" + _inl(" ".join(buf)) + "</p>")
    return "\n".join(out), toc

PROP_CSS = r"""<style>.pr{background:#fff;border:1px solid var(--bd);border-radius:12px;padding:8px 28px 28px;line-height:1.65}
.pr h1{font-size:25px;margin:20px 0 6px}.pr h2{font-size:19px;text-transform:none;letter-spacing:0;color:var(--fg);border-bottom:2px solid var(--ac);padding-bottom:4px;margin:34px 0 10px;scroll-margin-top:80px}
.pr h3{font-size:16px;margin:20px 0 6px;color:var(--ac)}.pr .tb{overflow-x:auto;margin:12px 0}.pr table{border-collapse:collapse;width:100%;font-size:14px}
.pr th{background:#eef5f7;text-align:left}.pr th,.pr td{border:1px solid var(--bd);padding:7px 10px;vertical-align:top}
.pr blockquote{margin:14px 0;padding:10px 16px;background:#fff8e1;border-left:5px solid #f5c542;border-radius:6px}
.pr code{background:#f0efe9;padding:1px 5px;border-radius:4px}.pr hr{border:0;border-top:1px solid var(--bd);margin:24px 0}.pr li{margin:4px 0}
.toc{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 14px}.toc a{font-size:13px;padding:4px 12px;border:1px solid var(--bd);background:#fff;border-radius:16px;text-decoration:none;color:var(--fg)}.toc a:hover{background:#eef5f7}</style>"""



# ---------- Páginas (la lógica común está en assets/app.js) ----------
ERRS = r"""window._err=function(m){if(document.getElementById('errbox'))return;document.body.insertAdjacentHTML('afterbegin','<div id="errbox" style="margin:20px;padding:14px;border:2px solid #d85a30;border-radius:10px;background:#fff3ee;font:14px system-ui"><b>Error en la página:</b> '+String(m).replace(/</g,'&lt;')+'<br><small>Copiá este texto y pasámelo. Si dice que no se pudo cargar data.json, abrí el sitio con python serve.py.</small></div>')};
window.addEventListener('error',function(e){_err(e.message+' ('+String(e.filename||'').split('/').pop()+':'+e.lineno+')')});
window.addEventListener('unhandledrejection',function(e){if(e.reason&&e.reason.__shown)return;_err((e.reason&&e.reason.message)||e.reason)});"""

def shell(body, script, mm=False):
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Tierras fiscales</title>'
            '<link rel="preconnect" href="https://fonts.googleapis.com">'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Source+Serif+4:wght@400;600;700&amp;display=swap">'
            '<link rel="stylesheet" href="style.css"></head><body><script>' + ERRS + '</script><div id="hd"></div>' + body +
            '<div id="ft"></div>' +
            ('<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"></script>' if mm else '') +
            '<script src="app.js"></script><script>' + script + '</script></body></html>')

JS_INICIO = r"""boot('index.html').then(({D})=>{
 const S=m=>{const s=Object.values(m.steps);return[['Etapas',s.length],['Decisiones',s.filter(x=>x.tipo==='d').length],['Actores',new Set(s.map(x=>x.actor)).size],['Modelos de nota',Object.values(m.docs).filter(d=>d.modelo).length]]};
 const cards=D.municipios.map(m=>`<div class="mc"><h3>${m.nombre}</h3><div class="mu">${m.titulo} · ${m.sub}</div>
  <div class="st">${S(m).map(([a,b])=>`<span><b>${b}</b> ${a}</span>`).join('')}</div>
  <div class="go">${[['flujograma.html','Flujograma'],['etapas.html','Etapas'],['propuesta.html','Propuesta']].map(([h,t])=>`<a class="btn" href="${h}?m=${m.id}">${t}</a>`).join('')}</div></div>`).join('');
 const rows=D.campos.map(([k,l])=>`<tr><td>${l}</td>${D.municipios.map(m=>`<td>${m.ficha[k]||'—'}</td>`).join('')}</tr>`).join('');
 const num=['Etapas','Decisiones','Actores','Modelos de nota'].map((l,i)=>`<tr><td>${l}</td>${D.municipios.map(m=>`<td>${S(m)[i][1]}</td>`).join('')}</tr>`).join('');
 app.innerHTML=`<main><h2>Elegí un municipio</h2><div class="grid">${cards}</div>
 <h2>Comparación</h2><div class="tb"><table class="cmp"><tr><th>Aspecto</th>${D.municipios.map(m=>`<th>${m.nombre}<br><span class="mu">${m.sigla}</span></th>`).join('')}</tr>${rows}
 <tr class="sep"><td colspan="${D.municipios.length+1}">En números (del flujo modelado)</td></tr>${num}</table></div>
 <h2>Lecturas cruzadas</h2><p class="mu">Observaciones propias a partir del texto de ambas normas; no son conclusiones jurídicas.</p>
 <div class="grid">${D.cruces.map(c=>`<div class="mc"><h3>${c.titulo}</h3><ul>${c.items.map(i=>`<li>${i}</li>`).join('')}</ul></div>`).join('')}</div></main>`;
});"""

JS_FLUJO = r"""boot('flujograma.html').then(async({M,mu})=>{
 lg.innerHTML=Object.values(mu.actores).map(a=>`<span class="chip"><i style="background:${a[1]}"></i>${a[0]}</span>`).join('');
 mermaid.initialize({startOnLoad:false,theme:'base',themeVariables:{fontSize:'16px',fontFamily:'Inter,system-ui,sans-serif',lineColor:'#6b7a80'},flowchart:{useMaxWidth:false,htmlLabels:true,curve:'basis',nodeSpacing:45,rankSpacing:55,padding:12}});
 try{const {svg}=await mermaid.render('mm',mu.mermaid);g.innerHTML=svg}catch(e){g.textContent='No se pudo dibujar el diagrama.';return}
 const s=g.querySelector('svg'),W=s.viewBox.baseVal.width;let k=1;
 const set=v=>{k=Math.max(.25,Math.min(2.5,v));s.style.cssText='max-width:none;height:auto;width:'+W*k+'px';zl.textContent=Math.round(k*100)+'%'};
 set(1);zi.onclick=()=>set(k+.15);zo.onclick=()=>set(k-.15);z1.onclick=()=>set(1);zf.onclick=()=>set((vp.clientWidth-45)/W);
 let d=null,mv=false;
 vp.onpointerdown=e=>{if(e.pointerType==='mouse'){d=[e.clientX,e.clientY,vp.scrollLeft,vp.scrollTop];mv=false}};
 window.onpointermove=e=>{if(!d)return;const x=e.clientX-d[0],y=e.clientY-d[1];if(Math.abs(x)+Math.abs(y)>4){mv=true;vp.classList.add('dr')}vp.scrollLeft=d[2]-x;vp.scrollTop=d[3]-y};
 window.onpointerup=()=>{d=null;vp.classList.remove('dr')};
 s.querySelectorAll('.node').forEach(n=>{const m=/^flowchart-(.+)-\d+$/.exec(n.id);if(m)n.onclick=()=>{if(!mv)location.href='etapas.html?m='+M+'#'+m[1]}});
});"""

JS_ETAPAS = r"""boot('etapas.html').then(({M,mu})=>{
 const key='done_'+M;let done={};try{done=JSON.parse(localStorage.getItem(key)||'{}')}catch(e){}
 const save=()=>{try{localStorage.setItem(key,JSON.stringify(done))}catch(e){}};
 const ks=Object.keys(mu.steps),ph=[];ks.forEach(k=>{if(!ph.includes(mu.steps[k].fase))ph.push(mu.steps[k].fase)});
 for(const[k,v]of Object.entries(mu.actores))f.add(new Option(v[0],k));
 const prog=()=>{const n=ks.filter(k=>done[k]).length;pg.value=n/ks.length;pt.textContent=n+' de '+ks.length+' etapas completadas'};
 list.innerHTML=ph.map(p=>`<h2>${p.replace(' ',' · ')}</h2>`+ks.filter(k=>mu.steps[k].fase===p).map(k=>{const s=mu.steps[k],a=mu.actores[s.actor];
  const docs=s.docs.map(d=>{const x=mu.docs[d];return x.modelo?`<a href="${x.modelo}" download>⬇ ${x.t}</a>`:`📄 ${x.t} <span class="mu">(${x.ref})</span>`}).join('<br>');
  const nx=s.next.map(([n,r])=>`<a href="#${n}">${r?r+' → ':''}${mu.steps[n].titulo}</a>`).join(' · ');
  return `<article class="card${done[k]?' ok':''}" id="${k}" data-a="${s.actor}" style="border-left-color:${a[1]}">
  <label><input type="checkbox" ${done[k]?'checked':''}><span>${s.titulo}</span></label>
  <div class="meta"><span class="tag" style="background:${a[1]}">${a[0]}</span>${s.arts?`<span class="mu">${s.arts}</span>`:''}${s.plazo?`<span>⏱ ${s.plazo}</span>`:''}</div>
  ${s.desc?`<p class="de">${s.desc}</p>`:''}${docs?`<div class="ex">${docs}</div>`:''}${nx?`<div class="ex mu">Sigue: ${nx}</div>`:''}</article>`}).join('')).join('');
 list.onchange=e=>{const c=e.target.closest('article');done[c.id]=e.target.checked;c.classList.toggle('ok',e.target.checked);save();prog()};
 f.onchange=()=>{list.querySelectorAll('article').forEach(c=>c.hidden=!!f.value&&c.dataset.a!==f.value);
  list.querySelectorAll('h2').forEach(h=>{let n=h.nextElementSibling,any=false;while(n&&n.tagName!=='H2'){if(!n.hidden)any=true;n=n.nextElementSibling}h.hidden=!any})};
 rs.onclick=()=>{if(!confirm('¿Borrar el seguimiento marcado?'))return;done={};save();list.querySelectorAll('article').forEach(c=>{c.classList.remove('ok');c.querySelector('input').checked=false});prog()};
 const go=()=>{const e=document.getElementById(location.hash.slice(1));if(e){e.hidden=false;e.scrollIntoView({block:'center'});e.classList.add('hl');setTimeout(()=>e.classList.remove('hl'),2200)}};
 prog();go();window.onhashchange=go;
});"""

JS_PROPUESTA = r"""boot('propuesta.html').then(({M,mu})=>{
 pp.innerHTML=mu.propuesta_html?`<div class="bar"><a class="btn" style="text-decoration:none" href="propuesta_${M}.md" download>⬇ Descargar .md</a></div>
 <div class="toc">${mu.toc.map(t=>`<a href="#${t[0]}">${t[1]}</a>`).join('')}</div><article class="pr">${mu.propuesta_html}</article>`:'<p class="mu">Todavía no hay propuesta cargada para este municipio.</p>';
});"""

PAGINAS = {
    "index.html": shell('<div id="app">Cargando…</div>', JS_INICIO),
    "flujograma.html": shell('<main><div class="bar"><b>Flujograma</b><button class="btn" id="zo">−</button><button class="btn" id="zi">+</button><button class="btn" id="z1">100%</button><button class="btn" id="zf">Ajustar al ancho</button><span class="mu" id="zl"></span></div>'
        '<p class="mu" style="margin:0">Arrastrá para moverte · tocá una etapa para ver su detalle.</p><div class="chips" id="lg"></div><div id="vp"><div id="g">Cargando diagrama…</div></div></main>', JS_FLUJO, True),
    "etapas.html": shell('<main><div class="bar"><b>Etapas del proceso</b></div><progress id="pg" max="1" value="0"></progress><div class="mu" id="pt"></div>'
        '<div class="bar"><select id="f"><option value="">Todos los actores</option></select><button class="btn" id="rs">Reiniciar seguimiento</button></div><div id="list">Cargando…</div></main>', JS_ETAPAS),
    "propuesta.html": shell('<main id="pp">Cargando…</main>', JS_PROPUESTA),
}

def main():
    OUT.mkdir(exist_ok=True)
    for p in OUT.iterdir():  # se limpia el contenido, no la carpeta (un servidor abierto en public sigue andando)
        shutil.rmtree(p) if p.is_dir() else p.unlink()
    for f in (ROOT / "assets").iterdir():
        shutil.copy(f, OUT / f.name)
    ms = []
    for mid in MUNICIPIOS:
        M = importlib.import_module(f"municipios.{mid}")
        (OUT / "modelos" / M.ID).mkdir(parents=True)
        docs = {}
        for k, d in M.DOCS.items():
            x = dict(t=d["t"], ref=d["ref"])
            if "body" in d:
                write_docx(OUT / "modelos" / M.ID / f"{k}.docx", d["t"], d["body"])
                x["modelo"] = f"modelos/{M.ID}/{k}.docx"
            docs[k] = x
        steps = {k: dict(fase=s[0], tipo=s[1], titulo=s[2], desc=M.DESC.get(k, ""), actor=s[3], arts=s[4],
                         plazo=s[5], docs=s[6], next=s[7]) for k, s in M.STEPS.items()}
        pmd, ph, toc = ROOT / "municipios" / M.PROPUESTA, "", []
        if pmd.exists():
            ph, toc = md2html(pmd.read_text(encoding="utf-8"))
            shutil.copy(pmd, OUT / f"propuesta_{M.ID}.md")
        ms.append(dict(id=M.ID, nombre=M.NOMBRE, titulo=M.SITIO_TITULO, sub=M.SITIO_SUB, sigla=M.SIGLA,
                       actores=M.ACTORES, steps=steps, docs=docs, mermaid=mermaid(M),
                       propuesta_html=ph, toc=[(i, html.escape(t)) for i, t in toc], ficha=M.FICHA))
    (OUT / "data.json").write_text(json.dumps(dict(municipios=ms, campos=CAMPOS, cruces=CRUCES), ensure_ascii=False), encoding="utf-8")
    for name, page in PAGINAS.items():
        (OUT / name).write_text(page, encoding="utf-8")
    print("OK:", ", ".join(f"{m['nombre']} ({len(m['steps'])} etapas)" for m in ms), "->", OUT)

if __name__ == "__main__":
    main()
