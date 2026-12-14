"""Datos de San Antonio Oeste – Ordenanza 7446 (tierras fiscales)."""
import re
ID = "sao"; NOMBRE = "San Antonio Oeste"; PROPUESTA = "sao_propuesta.md"
SITIO_TITULO = "Ordenanza 7446"; SITIO_SUB = "Régimen general de tierras fiscales"; SIGLA = "Ord. 7446"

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


def _ref(a):
    if a.strip() in ("", "—"):
        return ""
    if re.search(r"[A-Za-z]", a):
        return a
    return ("Arts. " if re.search(r"[,\-]", a) else "Art. ") + a
STEPS = {k: (*s[:4], _ref(s[4]), *s[5:]) for k, s in STEPS.items()}

FICHA = dict(
 norma="Ordenanza 7446 (Libro 38): régimen general de tierras fiscales",
 ambito="Toda la tierra fiscal municipal: parcelas generales, sociales, conjuntos de vivienda de interés social y especiales; también permisos precarios y comodatos",
 sancion="Sancionada el 25/02/2025 · Decreto 322/2025 (12/03/2025)",
 vias="Preadjudicación por RUSTIFIV y puntaje (generales y sociales); licitación o concurso (especiales); cesión por ordenanza con compensación en viviendas (conjuntos)",
 registro="Sí: RUSTIFIV (Registro Único de Solicitudes de Tierras Fiscales para Vivienda)",
 residencia="Más de 6 años en el ejido (8 años para extranjeros con residencia legal)",
 ingresos="Parcelas sociales: ingreso familiar no superior a un haber mínimo jubilatorio",
 seleccion="Puntaje (1 punto por año de residencia, 3 por discapacidad en el grupo familiar); empate por sorteo público",
 evaluacion="Comisión de Preadjudicación (2 concejales, 2 del Ejecutivo, 1 Revisor de Cuentas) y ordenanza del Concejo",
 impugnacion="Sí: lista publicada 5 días, 5 días para impugnar, resolución en 10 días, inapelable",
 plazo_pago="15 días hábiles desde la publicación de la preadjudicación",
 pago="Según Ordenanza Impositiva, con cuotas ajustables por índice tributario; sociales hasta 12 cuotas; refinanciación hasta 48 cuotas UTR",
 obra="Generales y sociales: planos 18 meses, inicio 24, final 48; hasta 3 convenios de renovación con Derecho de Oficina",
 transferencia="Intransferible entre particulares sin ordenanza; Certificado de Prioridad regulado",
 caducidad="Regulada, con restitución de mejoras útiles autorizadas por justiprecio",
 escrituracion="Regulada: requisitos y trámite a cargo del Municipio",
 fondos="A obras públicas (Art. 5, según Art. 144 de la Carta Orgánica) o pago de compromisos de obras ya realizadas",
 cupos="Sin cupos institucionales; puntaje adicional por discapacidad",
 diferenciacion="Solo parcelas sociales vs. generales (más cuotas en sociales); sin escala por ingreso",
)
