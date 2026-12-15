const $=s=>document.querySelector(s);
const PAGES=[['index.html','Inicio'],['flujograma.html','Flujograma'],['etapas.html','Etapas'],['propuesta.html','Propuesta']];
async function boot(page){
 let D;
 try{D=await fetch('data.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()})}
 catch(e){document.body.insertAdjacentHTML('afterbegin','<div style="margin:20px;padding:16px;border:2px solid #d85a30;border-radius:10px;background:#fff3ee;font:15px system-ui"><b>No se pudo cargar data.json.</b><br>Abrí el sitio desde un servidor y no con doble clic sobre el archivo: ejecutá <code>python serve.py</code> en la carpeta del proyecto (o <code>python -m http.server 8000</code> dentro de <code>public</code>) y entrá a <code>http://localhost:8000</code>.</div>');e.__shown=true;throw e}
 const ids=D.municipios.map(m=>m.id);
 let M=new URLSearchParams(location.search).get('m');
 if(!ids.includes(M)){try{M=localStorage.getItem('m')}catch(e){}}
 if(!ids.includes(M))M=ids[0];
 try{localStorage.setItem('m',M)}catch(e){}
 const mu=D.municipios.find(m=>m.id===M);
 document.title=PAGES.find(p=>p[0]===page)[1]+' – '+mu.sigla;
 $('#hd').innerHTML=`<header><div><h1>Tierras fiscales municipales<small>${page==='index.html'?'Comparador de ordenanzas':mu.titulo+' · '+mu.nombre}</small></h1></div>
 <nav>${PAGES.map(([h,t])=>`<a href="${h}?m=${M}"${h===page?' class="on"':''}>${t}</a>`).join('')}</nav>
 <label class="sel">Municipio <select id="msel">${D.municipios.map(m=>`<option value="${m.id}"${m.id===M?' selected':''}>${m.nombre}</option>`).join('')}</select></label></header>`;
 $('#msel').onchange=e=>{location.href=page+'?m='+e.target.value};
 $('#ft').innerHTML=`<footer class="site-footer"><div class="site-footer-inner"><div class="site-footer-grid">
 <div><p class="site-footer-brand">Tierras fiscales municipales</p><p class="site-footer-copy">${mu.titulo} · ${mu.nombre}</p></div>
 <div><h2>Contenido</h2>${PAGES.map(([h,t])=>`<a href="${h}?m=${M}">${t}</a>`).join('')}</div>
 <div><h2>Municipio</h2><a href="index.html?m=${M}">${mu.nombre}</a></div>
 <div><h2>Referencia</h2><p class="site-footer-copy">${mu.sigla}</p></div>
 </div></div></footer>`;
 return {D,M,mu};
}
