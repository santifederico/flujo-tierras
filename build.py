#!/usr/bin/env python3
"""Ordenanza 7446 (San Antonio Oeste) -> flujograma interactivo.
Uso: python build.py   (solo librería estándar)
Genera public/: index.html (flujograma), etapas.html, data.json, modelos/*.docx
Deploy: vercel --prod public   (o Output Directory = public)
"""
import json, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent / "public"

# ---------- 1. ACTORES ----------
ACTORES = {
    "vecino": ("Vecino/a solicitante", "#378ADD"),
    "dtf": ("Dirección de Tierras Fiscales", "#1D9E75"),
    "spds": ("Sec. Planificación y Des. Sustentable", "#639922"),
    "com": ("Comisión de Preadjudicación", "#BA7517"),
    "cd": ("Concejo Deliberante", "#7F77DD"),
    "pe": ("Intendente / Poder Ejecutivo", "#D85A30"),
    "dop": ("Dirección de Obras Particulares", "#D4537E"),
    "esc": ("Subdirección de Escrituración", "#888780"),
    "ds": ("Sec. Desarrollo Social", "#E0B000"),
}

# ---------- 2. DOCUMENTOS ----------
def cab(dest="Sr. Director de Tierras Fiscales"):
    return ["San Antonio Oeste, ___ de __________ de 20__", f"Al {dest}", "S / D", ""]

def nota(*cuerpo, dest="Sr. Director de Tierras Fiscales"):
    return cab(dest) + list(cuerpo) + ["", "Sin otro particular, saludo atte.", "",
        "Firma: ____________  Aclaración: ____________  DNI: ____________", "Domicilio / Tel. / Email: ____________"]

DOCS = {
    "anexo1": dict(t="Anexo I – Solicitud de parcela fiscal (RUSTIFIV)", ref="Art. 13-14 · PDF pág. 25",
        body=["SOLICITUD DE PARCELA FISCAL EN PLANTA URBANA – R.U.S.T.I.F.I.V.",
              "Declaro bajo promesa de verdad los siguientes datos:", "",
              "Apellido y nombres: ____________", "DNI: ____________  Discapacidad: ____________",
              "Estado civil: ____________", "Lugar y fecha de nacimiento: ____________",
              "Domicilio real: ____________", "E-mail: ____________  Teléfono: ____________", "",
              "GRUPO FAMILIAR", "Cónyuge/conviviente: ____________  DNI: ____________",
              "Hijos: ___  Menores: ___  Otros familiares a cargo: ___",
              "Familiar con discapacidad / parentesco: ____________", "",
              "Solicito parcela en: [ ] San Antonio Oeste  [ ] San Antonio Este (Puerto)  [ ] Las Grutas",
              "", "Fecha: ________   Firma: ____________"]),
    "ddjj_destino": dict(t="DDJJ – destino de vivienda familiar permanente", ref="Art. 20 inc. 5 (sociales)",
        body=nota("Declaro bajo juramento que la parcela solicitada será destinada únicamente a vivienda de uso familiar permanente.")),
    "ddjj_inmuebles": dict(t="DDJJ – no posesión de inmuebles (grupo familiar)", ref="Art. 20 inc. 6-7 (sociales)",
        body=nota("Los abajo firmantes, integrantes del grupo familiar, declaramos bajo juramento no poseer inmuebles ni tenencia en el país.",
                  "Integrantes (apellido, nombre, DNI, parentesco):", "1) ____________", "2) ____________", "3) ____________")),
    "impugnacion": dict(t="Nota de impugnación a la lista de preadjudicatarios", ref="Art. 24",
        body=nota("Me presento ante la Comisión de Preadjudicación a impugnar al/los postulante/s: ____________ (lista publicada el ___/___/20__).",
                  "Motivos: ____________", "Prueba que se acompaña: ____________",
                  "Se presenta dentro de los 5 días posteriores al vencimiento de la publicación.",
                  dest="Sr. Presidente de la Comisión de Preadjudicación de Tierras Fiscales")),
    "renovacion": dict(t="Solicitud de renovación de plazos (convenio)", ref="Art. 40-42",
        body=nota("Habiendo vencido el plazo de: [ ] presentación de planos [ ] inicio de obra [ ] final de obra, de la parcela ____________ (Ordenanza ____, contrato del ___/___/20__),",
                  "solicito la renovación de plazos y la suscripción del convenio N° [1 / 2 / 3].",
                  "Me comprometo a abonar el Derecho de Oficina que corresponda y las cuotas de pago previstas.")),
    "prioridad": dict(t="Solicitud de Certificado de Prioridad", ref="Art. 32-38",
        body=nota("Solicito Certificado de Prioridad sobre la parcela ____________, preadjudicada por Ordenanza ____ (fecha ___/___/20__), a favor de: ____________ DNI ____________.",
                  "Adjunto: planilla con firmas certificadas, libre deuda municipal y de Rentas, constancia de valor de tierra abonado, consentimiento conyugal (si corresponde), requisitos Art. 18 del nuevo titular.",
                  "Condición: [ ] con Final de Obra  [ ] sin Final de Obra.")),
    "refinanciacion": dict(t="Solicitud de refinanciación de deuda", ref="Art. 47",
        body=nota("Registrando deuda sobre la parcela ____________, solicito refinanciación bajo la modalidad: [ ] contado (valor del contrato + intereses) [ ] hasta 48 cuotas indexadas por UTR (convenio de refinanciación).")),
    "escrituracion": dict(t="Solicitud de escrituración / Título de Propiedad", ref="Art. 48-49",
        body=nota("Habiendo abonado la totalidad de la tierra, solicito el otorgamiento del Título de Propiedad de la parcela ____________.",
                  "Adjunto: acreditación de pago total, Certificado Final de Obra (o parcial en condiciones de habitabilidad y ≥20% de superficie), libre deuda municipal, libre deuda ART, CUIL/CUIT, declaración de datos personales y DNI certificados.")),
    "anexo2": dict(t="Anexo II – Contrato de Preadjudicación", ref="Art. 6 · PDF págs. 26-28"),
    "anexo3": dict(t="Anexo III – Permiso Precario de Ocupación", ref="Art. 6 · PDF págs. 29-32"),
    "anexo4": dict(t="Anexo IV – Contrato de Comodato", ref="Art. 2 · PDF págs. 33-34"),
}

# ---------- 3. PASOS: id: (fase, tipo, título, actor, arts, plazo, docs, siguientes[(id, rótulo)]) ----------
P = lambda *a: a
STEPS = {
 "s1": P("1 Inscripción", "t", "Inscripción en RUSTIFIV", "vecino", "13, 14, 18", "Acreditar domicilio en el ejido", ["anexo1"], [("s2", "")]),
 "s2": P("2 Planificación", "t", "Análisis de demanda y planificación", "spds", "13", "", [], [("s3", "")]),
 "s3": P("2 Planificación", "t", "Resolución fundada: parcelas disponibles, destino y valor", "spds", "15, 16", "", [], [("s4", "")]),
 "s4": P("3 Convocatoria", "t", "Convocatoria pública (radio, web, carteleras, libro de registro)", "spds", "15, 17", "Solicitudes: 15 días hábiles desde la publicación", [], [("s5", "")]),
 "s5": P("3 Convocatoria", "t", "Presentación de solicitud y requisitos", "vecino", "17, 18, 20", "15 días hábiles", ["ddjj_destino", "ddjj_inmuebles"], [("s6", "")]),
 "s6": P("4 Evaluación", "t", "Verificación de requisitos y puntaje (sociales: informe socioeconómico de Desarrollo Social)", "dtf", "18-20", "", [], [("s7", "")]),
 "s7": P("4 Evaluación", "d", "¿Empate de puntaje?", "com", "19", "", [], [("s7b", "sí"), ("s8", "no")]),
 "s7b": P("4 Evaluación", "t", "Sorteo público y Acta", "com", "19", "", [], [("s8", "")]),
 "s8": P("5 Dictamen", "t", "Dictamen de la Comisión (unánime o por mayoría)", "com", "9, 10, 22", "Quórum: 3 miembros", [], [("s9", "")]),
 "s9": P("5 Dictamen", "t", "Publicación de lista de probables preadjudicatarios", "dtf", "24", "5 días", [], [("s10", "")]),
 "s10": P("5 Dictamen", "d", "¿Hay impugnaciones?", "vecino", "24", "5 días para impugnar", [], [("s10b", "sí"), ("s11", "no")]),
 "s10b": P("5 Dictamen", "t", "Impugnación, traslado y resolución (inapelable)", "com", "24", "Traslado 48 h · resolución 10 días", ["impugnacion"], [("s11", "")]),
 "s11": P("6 Sanción", "t", "Ordenanza de preadjudicación (o permiso/comodato por Resolución)", "cd", "10", "2/3 para preadjudicación directa", ["anexo3", "anexo4"], [("s12", "")]),
 "s12": P("6 Sanción", "t", "Promulgación por decreto del Intendente", "pe", "—", "", [], [("s13", "")]),
 "s13": P("6 Sanción", "t", "Publicación de la preadjudicación", "dtf", "10", "5 días de publicación", [], [("s14", "")]),
 "s14": P("6 Sanción", "d", "¿Firmó y pagó dentro de 15 días hábiles?", "vecino", "10", "15 días hábiles desde 1° día de publicación", [], [("s15", "sí"), ("baja", "no")]),
 "baja": P("Salidas", "t", "Baja automática de la preadjudicación (DTF notifica al Concejo)", "dtf", "10", "", [], []),
 "s15": P("7 Contrato", "t", "Contrato de preadjudicación (Tenencia Condicionada)", "pe", "6, 39", "", ["anexo2"], [("s16", "")]),
 "s16": P("8 Obra", "t", "Presentación de planos", "vecino", "39", "18 meses (especiales 12)", [], [("s17", "")]),
 "s17": P("8 Obra", "t", "Inicio de obra", "dop", "39", "24 meses (especiales 18)", [], [("s18", "")]),
 "s18": P("8 Obra", "t", "Final de obra", "dop", "39", "48 meses", [], [("s19", "")]),
 "s19": P("8 Obra", "d", "¿Cumplió los plazos?", "dop", "39-42", "", [], [("s20", "sí"), ("ren", "no")]),
 "ren": P("8 Obra", "t", "Convenio de nuevos plazos + Derecho de Oficina (máx. 3)", "dtf", "40-42", "1°: 8 cuotas · 2°: 6 · 3°: 4", ["renovacion"], [("s20", "cumple"), ("cad", "3° convenio incumplido")]),
 "s20": P("9 Escrituración", "t", "Certificado Final de Obra y solicitud de escrituración", "vecino", "48", "180 días desde Final de Obra (Anexo II, cl. 7)", ["escrituracion"], [("s21", "")]),
 "s21": P("9 Escrituración", "t", "Escritura traslativa de dominio e inscripción", "esc", "49-50", "", [], []),
 "cad": P("Salidas", "t", "Caducidad (decreta el Ejecutivo; Hacienda fija pago de mejoras útiles autorizadas)", "pe", "43-46", "", [], []),
 "cp": P("Ramas", "t", "Certificado de Prioridad (cambio de titular)", "vecino", "32-38", "≥24 meses desde la preadjudicación; tierra pagada", ["prioridad"], [("cp2", "")]),
 "cp2": P("Ramas", "t", "Dictamen + Ordenanza; nuevo titular paga en 15 días hábiles", "cd", "33-34", "Impedimento 5 años (36 meses en disolución conyugal)", [], []),
 "ref": P("Ramas", "t", "Refinanciación de deuda sobre la tierra", "dtf", "47", "Contado o hasta 48 cuotas UTR", ["refinanciacion"], []),
}
# ramas laterales: se enlazan desde el contrato
STEPS["s15"][7].extend([("cp", "cede derechos"), ("ref", "con deuda")])

# ramas: parcelas especiales (Art. 28) y conjuntos de vivienda de interés social (Art. 26-27)
STEPS.update({
 "e1": P("Especiales", "t", "Licitación Pública o Concurso Público de Precios (bases y garantías por caso)", "pe", "28", "Pago: contado o cuotas UTR por ordenanza", [], [("e2", "")]),
 "e2": P("Especiales", "t", "Ordenanza de adjudicación (aprobación del Concejo)", "cd", "6, 28", "Plazos de obra: planos 12 m · inicio 18 m · final 48 m", [], [("s12", "")]),
 "c1": P("Conjuntos", "t", "Convenio de compensación con IPPV u organismo: 2 viviendas (≥45 m²) por hectárea cedida", "pe", "27 a", "Respetar cesiones para reservas fiscales y espacio público (Art. 26)", [], [("c2", "")]),
 "c2": P("Conjuntos", "t", "El Concejo ratifica el convenio", "cd", "27 b", "", [], [("c3", "")]),
 "c3": P("Conjuntos", "t", "Ordenanza específica de cesión de la tierra", "cd", "27 b", "", [], [("c4", "")]),
 "c4": P("Conjuntos", "t", "Verificación del cumplimiento del convenio antes del título de propiedad", "pe", "27 c", "", [], [("c5", "")]),
 "c5": P("Conjuntos", "t", "Viviendas recibidas pasan al patrimonio municipal (uso social; auditoría anual del Concejo)", "ds", "27 d", "No pueden adjudicarse definitivamente", [], []),
})
STEPS["s3"][7].extend([("e1", "parcela especial"), ("c1", "conjunto de viviendas")])

# ---------- 3b. DESCRIPCIÓN DE CADA ETAPA ----------
DESC = {
 "s1": "El interesado completa la solicitud (Anexo I) y se inscribe en el Registro Único de Solicitudes de Tierras Fiscales para Vivienda. Es requisito para las parcelas generales y sociales y exige acreditar domicilio en el ejido municipal.",
 "s2": "La Secretaría analiza la demanda registrada en el RUSTIFIV y elabora la planificación de las parcelas a ofrecer.",
 "s3": "Por resolución fundada, y en acuerdo con otras áreas municipales, se declaran las parcelas disponibles, se fija su destino y el valor de la tierra según la Ordenanza Impositiva u otra específica.",
 "s4": "Las parcelas disponibles se ofrecen en medios radiales, en la web municipal y en carteleras del municipio y de las delegaciones de Las Grutas y San Antonio Este, con plano de las parcelas. El detalle se asienta en un libro habilitado. Se aplica a nuevos planes de urbanización.",
 "s5": "Dentro de los 15 días hábiles de la publicación, los interesados presentan su solicitud. Para parcelas sociales se suman declaraciones juradas, constancias de no propiedad, ingreso familiar acotado, 6 años de residencia y alguna condición del Art. 20 (familia numerosa, mayores de 65, monoparental o discapacidad).",
 "s6": "La Dirección de Tierras Fiscales verifica los requisitos del Art. 18 y asigna puntaje: 1 punto por año de residencia en el ejido urbano y 3 por discapacidad en el grupo familiar. En parcelas sociales, Desarrollo Social aporta el informe socioeconómico ambiental.",
 "s7": "Si dos o más aspirantes quedan empatados en puntaje, se define por sorteo público.",
 "s7b": "La Comisión invita a los aspirantes al sorteo público y se labra un Acta de lo actuado.",
 "s8": "La Comisión (2 concejales, 2 representantes del Ejecutivo y un Revisor de Cuentas) emite dictamen con quórum de 3 miembros. Solo los dictámenes unánimes o por mayoría pueden tratarse en el Concejo.",
 "s9": "Durante 5 días se publica la lista de probables preadjudicatarios en la cartelera de la Dirección, en las redes oficiales y en medios de comunicación.",
 "s10": "Vencida la publicación, hay 5 días para presentar impugnaciones ante la Comisión. Si no hay ninguna, el trámite sigue al Concejo.",
 "s10b": "Se da traslado al impugnado por 48 horas para que conteste y aporte prueba. La Comisión resuelve en 10 días, en general sin apertura a prueba, y su resolución es inapelable. El Concejo no puede sancionar la ordenanza hasta cumplir este paso.",
 "s11": "El Concejo aprueba o deniega la preadjudicación mediante ordenanza (los permisos precarios y comodatos, por resolución), siempre con dictamen previo de la Comisión. Con los dos tercios de sus miembros puede preadjudicar en forma directa por razones fundadas.",
 "s12": "El Intendente promulga la ordenanza por decreto, refrendado por el Secretario de Planificación y Desarrollo Sustentable (ejemplo: Decreto 322/2025).",
 "s13": "La preadjudicación se publica 5 días en medios locales o redes sociales. Desde el primer día de publicación corren 15 días hábiles para firmar el contrato y abonar los montos establecidos.",
 "s14": "Si el preadjudicatario no firma ni paga dentro del plazo, la preadjudicación queda sin efecto de forma automática.",
 "baja": "La Secretaría de Planificación, a través de la Dirección de Tierras, notifica al Concejo la baja por incumplimiento.",
 "s15": "Se firma el Contrato de Preadjudicación (Anexo II), que otorga la tenencia condicionada de la parcela y fija precio, forma de pago, obligación de construir y plazos. Lleva la leyenda de intransferibilidad entre particulares sin consentimiento municipal por ordenanza.",
 "s16": "Primer hito de obra: presentar el proyecto. Pueden usarse planos municipales de la Dirección de Obras Particulares, sin costo para quien acredite ingresos de hasta 2 haberes mínimos. Los plazos corren desde la firma o desde que la parcela cuenta con red eléctrica y agua potable.",
 "s17": "Se inician las obras de acuerdo con el plano aprobado, dentro del plazo contractual.",
 "s18": "Se finaliza la construcción y se solicita el Certificado Final de Obra.",
 "s19": "Si vence alguno de los plazos contractuales (planos, inicio o final de obra), puede pedirse su renovación. Si se cumplieron, se pasa a la escrituración.",
 "ren": "El Ejecutivo puede renovar plazos mediante hasta tres convenios sucesivos, cada vez más cortos, con pago de Derecho de Oficina según el atraso (en generales y sociales, del 5 % al 50 % del valor de la tierra). Tras el tercer incumplimiento no se pueden firmar más convenios y se avanza hacia la caducidad.",
 "s20": "Con la obra terminada, el titular obtiene el Final de Obra y presenta la documentación: pago total de la tierra, libres deuda, CUIL/CUIT, DNI y declaración de datos. El Anexo II otorga 180 días para cumplimentar los requisitos.",
 "s21": "La Subdirección de Escrituración tramita la escritura traslativa de dominio ante Catastro y el Registro de la Propiedad. Por excepción, y con ordenanza, puede intervenir un escribano particular o la Escribanía General de Gobierno.",
 "cad": "Si el preadjudicatario incumple la obligación principal o el contrato, el Ejecutivo puede decretar la caducidad sin derecho a reclamo. Solo se restituye el valor justipreciado de las mejoras útiles autorizadas, y Hacienda fija la forma de pago.",
 "cp": "Permite que un preadjudicatario ceda su lugar a otra persona con prioridad. Requiere 24 meses desde la preadjudicación, tierra pagada, libres deuda, consentimiento conyugal y que el nuevo titular cumpla los requisitos. Ninguna de las partes puede acceder a lotes sociales o generales en los siguientes 5 años.",
 "cp2": "La Comisión dictamina y el Concejo sanciona la ordenanza. El nuevo titular abona en 15 días hábiles: 100 % del valor de la tierra si cumple los requisitos del RUSTIFIV, o 150 % si no (hay condiciones distintas para familiares directos y parcelas sociales).",
 "ref": "Quien tiene deuda sobre la tierra puede refinanciarla: al contado con intereses, o en hasta 48 cuotas con indexación mensual por UTR, mediante convenio con la Dirección de Tierras Fiscales.",
 "e1": "Las parcelas especiales (turísticas, industriales, de servicios, de mayor tamaño o ubicación calificada) se adjudican por licitación pública o concurso público de precios, con bases y garantías definidas en cada caso.",
 "e2": "El Concejo aprueba la adjudicación mediante ordenanza. Luego sigue el circuito de promulgación, contrato y obra, con los plazos de parcelas especiales y pago de contado o en cuotas según ordenanza.",
 "c1": "Antes de ceder tierras a un organismo (IPPV, sindicatos, mutuales u otros), el Ejecutivo firma un convenio por el cual, por cada hectárea cedida, el Municipio recibe 2 viviendas de al menos 45 m².",
 "c2": "El Concejo toma conocimiento del convenio de compensación y ratifica su contenido.",
 "c3": "Se sanciona una ordenanza específica que cede la tierra fiscal al organismo responsable del programa.",
 "c4": "Antes de otorgar el título de propiedad al organismo, el Ejecutivo verifica que se cumplió la compensación pactada.",
 "c5": "Las viviendas entregadas pasan al patrimonio municipal, no pueden adjudicarse en forma definitiva y se destinan a necesidades sociales, sanitarias o educacionales. Las administra Desarrollo Social y el Concejo las audita cada año.",
}

# ---------- 4. MERMAID ----------
def mermaid():
    L = ["flowchart TD"]
    for k, (f, tp, t, a, *_r) in STEPS.items():
        lab = f'"{t}<br/><i>{ACTORES[a][0]}</i>"'
        L.append(f"  {k}{{{lab}}}" if tp == "d" else f"  {k}[{lab}]")
    for k, s in STEPS.items():
        for n, r in s[7]:
            L.append(f"  {k} -->|{r}| {n}" if r else f"  {k} --> {n}")
    for a, (_, c) in ACTORES.items():
        L.append(f"  classDef {a} fill:{c}22,stroke:{c},color:#222,stroke-width:2px")
    for k, s in STEPS.items():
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

# ---------- 6. APP ESTÁTICA ----------
CSS = r"""<style>:root{color-scheme:light;--bg:#f6f5f1;--fg:#1f2a2e;--mu:#667075;--bd:#e3e1d9;--card:#fff;--ac:#1d6f8a}
*{box-sizing:border-box}body{margin:0;font:15px/1.55 system-ui,-apple-system,Segoe UI,sans-serif;background:var(--bg);color:var(--fg)}
header{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid var(--bd);display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 18px;flex-wrap:wrap}
header h1{font-size:17px;margin:0;line-height:1.2}header small{display:block;color:var(--mu);font-weight:400;font-size:12px}
nav a{display:inline-block;padding:7px 16px;border-radius:20px;text-decoration:none;color:var(--fg);font-weight:600;font-size:14px}
nav a.on{background:var(--ac);color:#fff}main{max-width:1100px;margin:auto;padding:16px 18px 48px}
.mu{color:var(--mu);font-size:13px}.bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:10px 0}
.btn{border:1px solid var(--bd);background:#fff;border-radius:8px;padding:6px 12px;font:inherit;font-weight:600;cursor:pointer;color:var(--fg)}.btn:hover{background:#eef5f7}
.chips{display:flex;flex-wrap:wrap;gap:6px 14px;margin:8px 0 12px}.chip{font-size:13px;display:inline-flex;align-items:center;gap:6px}.chip i{width:14px;height:14px;border-radius:4px;display:inline-block}
#vp{height:calc(100vh - 215px);min-height:420px;overflow:auto;background:#fff;border:1px solid var(--bd);border-radius:12px;cursor:grab}
#vp.dr{cursor:grabbing;user-select:none}#g{padding:20px;width:max-content}.node{cursor:pointer}
h2{font-size:15px;text-transform:uppercase;letter-spacing:.05em;color:var(--ac);margin:26px 0 8px}
.card{background:var(--card);border:1px solid var(--bd);border-left:6px solid var(--ac);border-radius:10px;padding:12px 16px;margin:10px 0;scroll-margin-top:90px;transition:box-shadow .3s,background .3s}
.card.ok{opacity:.6}.card.hl{box-shadow:0 0 0 3px #f5c542}.card[hidden],h2[hidden]{display:none}
.card label{font-weight:700;font-size:16px;display:flex;gap:10px;align-items:flex-start;cursor:pointer}.card input{margin-top:5px;width:18px;height:18px;flex:none}
.meta{margin:4px 0 2px 28px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}.tag{font-size:12px;padding:2px 10px;border-radius:12px;color:#fff;font-weight:600}
.de{margin:6px 0 4px 28px;color:#3b474b}.ex{margin:4px 0 0 28px;font-size:14px}.ex a{color:var(--ac)}
select{padding:7px 10px;border:1px solid var(--bd);border-radius:8px;font:inherit;background:#fff}progress{width:100%;height:10px;accent-color:var(--ac)}</style>"""

def page(title, active, body):
    nav = "".join(f'<a href="{h}"{" class=on" if h == active else ""}>{t}</a>'
                  for h, t in [("index.html", "Flujograma"), ("etapas.html", "Etapas"), ("propuesta.html", "Propuesta")])
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><title>' + title + '</title>' + CSS +
            '</head><body><header><h1>Ordenanza 7446<small>Tierras fiscales · San Antonio Oeste</small></h1><nav>' + nav +
            '</nav></header>' + body + '</body></html>')

FLUJO = r"""<main><div class="bar"><b>Flujograma</b>
<button class="btn" id="zo">−</button><button class="btn" id="zi">+</button><button class="btn" id="z1">100%</button><button class="btn" id="zf">Ajustar al ancho</button><span class="mu" id="zl"></span></div>
<p class="mu" style="margin:0">Arrastrá para moverte · tocá una etapa para ver su detalle.</p>
<div class="chips" id="lg"></div><div id="vp"><div id="g">Cargando diagrama…</div></div></main>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"></script>
<script>
fetch('data.json').then(r=>r.json()).then(async D=>{
 lg.innerHTML=Object.values(D.actores).map(a=>`<span class="chip"><i style="background:${a[1]}"></i>${a[0]}</span>`).join('');
 mermaid.initialize({startOnLoad:false,theme:'base',themeVariables:{fontSize:'16px',fontFamily:'system-ui,sans-serif',lineColor:'#6b7a80'},flowchart:{useMaxWidth:false,htmlLabels:true,curve:'basis',nodeSpacing:45,rankSpacing:55,padding:12}});
 try{const {svg}=await mermaid.render('mm',D.mermaid);g.innerHTML=svg}catch(e){g.textContent='No se pudo dibujar el diagrama.';return}
 const s=g.querySelector('svg'),W=s.viewBox.baseVal.width;let k=1;
 const set=v=>{k=Math.max(.25,Math.min(2.5,v));s.style.cssText='max-width:none;height:auto;width:'+W*k+'px';zl.textContent=Math.round(k*100)+'%'};
 set(1);zi.onclick=()=>set(k+.15);zo.onclick=()=>set(k-.15);z1.onclick=()=>set(1);zf.onclick=()=>set((vp.clientWidth-45)/W);
 let d=null,mv=false;
 vp.onpointerdown=e=>{if(e.pointerType==='mouse'){d=[e.clientX,e.clientY,vp.scrollLeft,vp.scrollTop];mv=false}};
 window.onpointermove=e=>{if(!d)return;const x=e.clientX-d[0],y=e.clientY-d[1];if(Math.abs(x)+Math.abs(y)>4){mv=true;vp.classList.add('dr')}vp.scrollLeft=d[2]-x;vp.scrollTop=d[3]-y};
 window.onpointerup=()=>{d=null;vp.classList.remove('dr')};
 s.querySelectorAll('.node').forEach(n=>{const m=/^flowchart-(.+)-\d+$/.exec(n.id);if(m)n.onclick=()=>{if(!mv)location.href='etapas.html#'+m[1]}});
});
</script>"""

ETAPAS = r"""<main><div class="bar"><b>Etapas del proceso</b></div>
<progress id="pg" max="1" value="0"></progress><div class="mu" id="pt"></div>
<div class="bar"><select id="f"><option value="">Todos los actores</option></select><button class="btn" id="rs">Reiniciar seguimiento</button></div>
<div id="list">Cargando…</div></main>
<script>
let done={};try{done=JSON.parse(localStorage.getItem('done')||'{}')}catch(e){}
const save=()=>{try{localStorage.setItem('done',JSON.stringify(done))}catch(e){}};
fetch('data.json').then(r=>r.json()).then(D=>{
 const ks=Object.keys(D.steps),ph=[];ks.forEach(k=>{if(!ph.includes(D.steps[k].fase))ph.push(D.steps[k].fase)});
 for(const[k,v]of Object.entries(D.actores))f.add(new Option(v[0],k));
 const prog=()=>{const n=ks.filter(k=>done[k]).length;pg.value=n/ks.length;pt.textContent=n+' de '+ks.length+' etapas completadas'};
 list.innerHTML=ph.map(p=>`<h2>${p.replace(' ',' · ')}</h2>`+ks.filter(k=>D.steps[k].fase===p).map(k=>{const s=D.steps[k],a=D.actores[s.actor];
  const docs=s.docs.map(d=>{const x=D.docs[d];return x.modelo?`<a href="${x.modelo}" download>⬇ ${x.t}</a>`:`📄 ${x.t} <span class="mu">(${x.ref})</span>`}).join('<br>');
  const nx=s.next.map(([n,r])=>`<a href="#${n}">${r?r+' → ':''}${D.steps[n].titulo}</a>`).join(' · ');
  return `<article class="card${done[k]?' ok':''}" id="${k}" data-a="${s.actor}" style="border-left-color:${a[1]}">
  <label><input type="checkbox" ${done[k]?'checked':''}><span>${s.titulo}</span></label>
  <div class="meta"><span class="tag" style="background:${a[1]}">${a[0]}</span><span class="mu">Art. ${s.arts}</span>${s.plazo?`<span>⏱ ${s.plazo}</span>`:''}</div>
  ${s.desc?`<p class="de">${s.desc}</p>`:''}${docs?`<div class="ex">${docs}</div>`:''}${nx?`<div class="ex mu">Sigue: ${nx}</div>`:''}</article>`}).join('')).join('');
 list.onchange=e=>{const c=e.target.closest('article');done[c.id]=e.target.checked;c.classList.toggle('ok',e.target.checked);save();prog()};
 f.onchange=()=>{list.querySelectorAll('article').forEach(c=>c.hidden=!!f.value&&c.dataset.a!==f.value);
  list.querySelectorAll('h2').forEach(h=>{let n=h.nextElementSibling,any=false;while(n&&n.tagName!=='H2'){if(!n.hidden)any=true;n=n.nextElementSibling}h.hidden=!any})};
 rs.onclick=()=>{if(!confirm('¿Borrar el seguimiento marcado?'))return;done={};save();list.querySelectorAll('article').forEach(c=>{c.classList.remove('ok');c.querySelector('input').checked=false});prog()};
 const go=()=>{const e=document.getElementById(location.hash.slice(1));if(e){e.hidden=false;e.scrollIntoView({block:'center'});e.classList.add('hl');setTimeout(()=>e.classList.remove('hl'),2200)}};
 prog();go();window.onhashchange=go;
});
</script>"""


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


def main():
    (OUT / "modelos").mkdir(parents=True, exist_ok=True)
    docs = {}
    for k, d in DOCS.items():
        x = dict(t=d["t"], ref=d["ref"])
        if "body" in d:
            write_docx(OUT / "modelos" / f"{k}.docx", d["t"], d["body"])
            x["modelo"] = f"modelos/{k}.docx"
        docs[k] = x
    steps = {k: dict(fase=s[0], tipo=s[1], titulo=s[2], desc=DESC.get(k, ''), actor=s[3], arts=s[4], plazo=s[5], docs=s[6], next=s[7])
             for k, s in STEPS.items()}
    data = dict(actores=ACTORES, steps=steps, docs=docs, mermaid=mermaid())
    (OUT / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    md = OUT.parent / "propuesta.md"
    if md.exists():
        cuerpo, toc = md2html(md.read_text(encoding="utf-8"))
        idx = "".join(f'<a href="#{i}">{html.escape(t)}</a>' for i, t in toc)
        (OUT / "propuesta.html").write_text(page("Propuesta – Ord. 7446", "propuesta.html", PROP_CSS +
            '<main><div class="bar"><a class="btn" style="text-decoration:none" href="propuesta.md" download>⬇ Descargar .md</a></div>'
            '<div class="toc">' + idx + '</div><article class="pr">' + cuerpo + '</article></main>'), encoding="utf-8")
        shutil.copy(md, OUT / "propuesta.md")
    (OUT / "index.html").write_text(page("Flujograma – Ord. 7446", "index.html", FLUJO), encoding="utf-8")
    (OUT / "etapas.html").write_text(page("Etapas – Ord. 7446", "etapas.html", ETAPAS), encoding="utf-8")
    print(f"OK: {len(steps)} etapas, {len(docs)} documentos -> {OUT}")

if __name__ == "__main__":
    main()
