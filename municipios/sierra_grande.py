"""Datos de Sierra Grande – Ordenanza 1786/2026 (loteo Mza 555, B° 25 de Mayo)."""
ID = "sierra_grande"; NOMBRE = "Sierra Grande"; PROPUESTA = "sierra_grande_propuesta.md"
# ---------- 1. DATOS DEL MUNICIPIO ----------
SITIO_TITULO = "Ordenanza 1786/2026"
SITIO_SUB = "Venta de parcelas · Mza 555, B° 25 de Mayo · Sierra Grande"
SIGLA = "Ord. 1786/2026"

ACTORES = {
    "vecino": ("Postulante / vecino/a", "#378ADD"),
    "obras": ("Obras, Planeamiento y Tierras y Catastro", "#1D9E75"),
    "pe": ("Poder Ejecutivo Municipal", "#D85A30"),
    "cm": ("Concejo Municipal", "#7F77DD"),
    "com": ("Comisión Evaluadora de Postulantes", "#BA7517"),
    "tc": ("Tribunal de Contralor / Boletín Oficial", "#888780"),
}

# ---------- 2. DOCUMENTOS ----------
def cab(dest="Comisión Evaluadora de Postulantes"):
    return ["Sierra Grande, ___ de __________ de 20__", f"A la {dest}" if dest.startswith("Comisión") else f"Al {dest}", "S / D", ""]

def nota(*cuerpo, dest="Comisión Evaluadora de Postulantes"):
    return cab(dest) + list(cuerpo) + ["", "Sin otro particular, saludo atte.", "",
        "Firma: ____________  Aclaración: ____________  DNI: ____________", "Domicilio / Tel. / Email: ____________"]

DOCS = {
    "postulacion": dict(t="Nota de postulación + checklist de documentación", ref="Arts. 9-11 · Anexo II",
        body=nota("Me postulo para la adjudicación de una parcela de la Manzana 555, Barrio 25 de Mayo (Ord. 1786/2026).",
                  "Declaro cumplir los requisitos del Anexo II y acompaño:",
                  "[ ] Fotocopia de DNI del solicitante y del grupo familiar",
                  "[ ] Acreditación de residencia (DNI o declaración jurada ante la Comisaría local), 5 años anteriores",
                  "[ ] Certificado de Libre Deuda Municipal y de Faltas",
                  "[ ] Certificado de HIPARSA (existencia o inexistencia de inmuebles o adjudicaciones)",
                  "[ ] Certificado del IPPV (existencia o inexistencia de adjudicaciones o soluciones habitacionales)",
                  "[ ] Constancia municipal (adjudicaciones, convenios, permisos y ocupación de inmuebles municipales)",
                  "[ ] Certificado de Antecedentes Penales",
                  "[ ] Certificado del Registro de Deudores Alimentarios Morosos (REDAM)",
                  "[ ] Certificado Único de Discapacidad (CUD), si corresponde",
                  "[ ] Acreditación de ingresos propios (recibo de haberes, monotributo o inscripción como independiente)",
                  "[ ] Declaración jurada de no titularidad ni ocupación de inmuebles",
                  "[ ] Declaración jurada de conocimiento y cumplimiento de requisitos")),
    "ddjj_titularidad": dict(t="DDJJ – no titularidad ni ocupación de inmuebles", ref="Anexo II, 2 k",
        body=nota("Declaro bajo juramento no ser titular, cotitular, adjudicatario, poseedor ni ocupante efectivo de inmueble alguno en la localidad de Sierra Grande, ni encontrarme en ninguna situación incompatible con la adjudicación conforme al Anexo II de la Ord. 1786/2026.")),
    "ddjj_cumplimiento": dict(t="DDJJ – conocimiento y cumplimiento de requisitos", ref="Anexo II, 2 l",
        body=nota("Declaro bajo juramento conocer y cumplir la totalidad de los requisitos, condiciones y exigencias del Anexo II de la Ord. 1786/2026, asumiendo responsabilidad por la veracidad y exactitud de la información y documentación proporcionada.")),
    "ddjj_residencia": dict(t="DDJJ – residencia efectiva (5 años)", ref="Anexo II, 1 b y 2 b",
        body=nota("Declaro bajo juramento residir de manera efectiva e inmediata anterior en la localidad de Sierra Grande desde el ___/___/____ (mínimo cinco años previos a la solicitud).",
                  "Domicilio: ____________", "(Esta declaración se efectúa ante la Comisaría local.)")),
    "cupo": dict(t="Nota de postulación al cupo institucional", ref="Art. 7-8",
        body=nota("Solicito ser incluido/a en el cupo institucional de 3 parcelas, por desempeñarme como personal en servicio activo de: [ ] Salud Pública  [ ] Bomberos Voluntarios  [ ] Fuerzas de Seguridad.",
                  "Repartición: ____________  Legajo / Nº: ____________",
                  "Adjunto constancia de servicio activo emitida por la repartición y acredito residencia en la localidad.")),
    "pago": dict(t="Nota de opción de modalidad de pago", ref="Art. 13",
        body=nota("Habiendo resultado adjudicatario/a del Lote ___ de la Manzana 555, opto por la siguiente modalidad de pago:",
                  "[ ] a) Contado al momento de la firma del convenio",
                  "[ ] b) 50 % al firmar el convenio y saldo en 2 cuotas iguales, mensuales y consecutivas",
                  "[ ] c) 50 % al firmar el convenio y saldo en 6 cuotas iguales, mensuales y consecutivas, con interés de cartera activa del Banco de la Nación Argentina sobre el saldo",
                  dest="Sr./Sra. Intendente/a Municipal")),
    "ordenanza": dict(t="Ordenanza 1786/2026", ref="PDF págs. 2-6"),
    "decreto": dict(t="Decreto 618/26 (promulgación)", ref="PDF pág. 1"),
    "anexo1": dict(t="Anexo I – Plano del anteproyecto de fraccionamiento (Mza 555)", ref="PDF pág. 7"),
    "anexo2": dict(t="Anexo II – Requisitos y Criterios", ref="Art. 9 · PDF págs. 8-9"),
}

# ---------- 3. PASOS: id: (fase, tipo, título, actor, referencia, plazo, docs, siguientes[(id, rótulo)]) ----------
P = lambda *a: a
STEPS = {
 "p1": P("1 Sanción", "t", "Estudios técnicos y anteproyecto de fraccionamiento (26 parcelas)", "obras", "Considerandos · Art. 1", "", ["anexo1"], [("p2", "")]),
 "p2": P("1 Sanción", "t", "Sanción de la Ordenanza 1786/2026 (30/10/2026)", "cm", "Arts. 1-16", "Aprobada por unanimidad (7 concejales)", ["ordenanza", "anexo2"], [("p3", "")]),
 "p3": P("1 Sanción", "t", "Promulgación por Decreto 618/26 (02/11/2026)", "pe", "Art. 14 · Decreto Arts. 1-5", "", ["decreto"], [("p4", "")]),
 "p4": P("1 Sanción", "t", "Copia a Tribunal de Contralor, Boletín Oficial y áreas competentes", "tc", "Art. 15 · Decreto Arts. 2-3", "", [], [("p5", "")]),
 "p5": P("2 Preparación", "t", "Mensura definitiva de las parcelas", "obras", "Art. 1", "La norma no fija plazo", [], [("d1", "")]),
 "d1": P("2 Preparación", "d", "¿Qué tipo de parcela?", "pe", "Arts. 5-7", "", [], [("v1", "Lote 017"), ("l1", "5 lotes a licitar"), ("g1", "20 parcelas de demanda general")]),
 "v1": P("3 Venta directa", "t", "Venta directa del Lote 017 (regulariza un préstamo de uso precario vencido)", "pe", "Art. 6", "Valor: Ord. 1700/2025 · pago: Art. 13", [], [("c1", "")]),
 "l1": P("4 Licitación", "t", "Pliego de Bases y llamado a Licitación Pública (Lotes 001, 004, 014, 015, 016)", "pe", "Art. 5", "Valor base: Ord. 1700/2025 · pago según pliego", [], [("l2", "")]),
 "l2": P("4 Licitación", "t", "Recepción de ofertas y adjudicación", "pe", "Art. 5", "Según pliego", [], [("f1", "")]),
 "g1": P("5 Demanda general", "t", "Difusión del llamado a inscripción", "pe", "Art. 10", "Mínimo 15 días antes de la apertura de la convocatoria", [], [("g2", "")]),
 "g2": P("5 Demanda general", "t", "Inscripción y presentación de documentación", "vecino", "Art. 9 · Anexo II", "", ["postulacion", "ddjj_titularidad", "ddjj_cumplimiento", "ddjj_residencia", "cupo"], [("g3", "")]),
 "g3": P("5 Demanda general", "t", "Análisis de documentación y dictamen de habilitación", "com", "Art. 11 · Anexo II", "", [], [("g4", "")]),
 "g4": P("5 Demanda general", "d", "¿Quedó habilitado?", "com", "Arts. 11-12", "", [], [("g5", "sí"), ("excl", "no")]),
 "g5": P("5 Demanda general", "t", "Convocatoria al Sorteo Público (fecha, hora y lugar)", "pe", "Art. 12 inc. 1", "Difusión con 3 días hábiles como mínimo", [], [("g6", "")]),
 "g6": P("5 Demanda general", "t", "Sorteo previo y exclusivo del cupo institucional (3 parcelas)", "pe", "Arts. 7, 8, 12 inc. 2", "Acto público con autoridades y concejales designados", [], [("g7", "")]),
 "g7": P("5 Demanda general", "t", "Sorteo Público General (no beneficiados del cupo y remanentes)", "pe", "Arts. 8, 12", "", [], [("c1", "")]),
 "c1": P("6 Adjudicación", "t", "Notificación fehaciente al adjudicatario (por orden del sorteo o de suplentes)", "pe", "Art. 13", "", [], [("c2", "")]),
 "c2": P("6 Adjudicación", "d", "¿Compareció, firmó y pagó en 5 días hábiles?", "vecino", "Art. 13", "5 días hábiles desde la notificación", ["pago"], [("c3", "sí"), ("c4", "no")]),
 "c3": P("6 Adjudicación", "t", "Convenio de ocupación provisoria y pago (contado, 50 % + 2 cuotas o 50 % + 6 cuotas)", "pe", "Arts. 4, 13", "", [], [("f1", "")]),
 "c4": P("6 Adjudicación", "t", "Decae la adjudicación: se convoca al siguiente suplente", "pe", "Art. 13", "", [], [("c1", "siguiente suplente")]),
 "f1": P("7 Fondos", "t", "Al menos el 50 % de lo recaudado va a red eléctrica y agua potable del loteo", "pe", "Art. 3", "", [], []),
 "excl": P("Salidas", "t", "Exclusión del postulante", "com", "Anexo II", "", [], []),
}

# ---------- 3b. DESCRIPCIÓN DE CADA ETAPA ----------
DESC = {
 "p1": "La Secretaría de Obras, Planeamiento y Urbanismo, junto con la Subsecretaría de Tierras y Catastro, realizó los estudios técnicos y de factibilidad y el Anteproyecto de Fraccionamiento (Anexo I): Manzana 555 del Barrio 25 de Mayo, con 26 parcelas urbanas.",
 "p2": "El Concejo aprueba el fraccionamiento, autoriza la venta de las parcelas, crea la Comisión Evaluadora, aprueba los requisitos del Anexo II y fija el régimen de adjudicación. Fue aprobada por unanimidad.",
 "p3": "El Ejecutivo recibe la ordenanza (Art. 64 inc. 11 de la Carta Orgánica, según el decreto) y la promulga por Decreto 618/26, refrendado por la Secretaría de Gobierno.",
 "p4": "Se gira copia del decreto al Tribunal de Contralor, al Concejo y al Boletín Oficial, y las áreas municipales toman conocimiento.",
 "p5": "El fraccionamiento queda sujeto a mensura definitiva. La norma no indica plazo ni responsable de la mensura.",
 "d1": "Las 26 parcelas tienen tres tratamientos: el Lote 017 (venta directa), los Lotes 001, 004, 014, 015 y 016 (licitación) y el resto, 20 parcelas por diferencia (26 − 1 − 5), para la demanda general por sorteo.",
 "v1": "Se autoriza de forma excepcional la venta directa del Lote 017 a la vecina que tenía un préstamo de uso precario ya vencido, para regularizar su situación dominial. El valor es el de la tierra fiscal de la Ord. 1700/2025 y el pago sigue las opciones del Art. 13.",
 "l1": "Por su ubicación y superficie, los Lotes 001, 004, 014, 015 y 016 se venden por Licitación Pública. El valor base surge de la Ord. 1700/2025 y la modalidad de pago, de las condiciones del pliego.",
 "l2": "Se reciben las ofertas y se adjudica según el pliego. La ordenanza no detalla este procedimiento.",
 "g1": "El Ejecutivo difunde el llamado a inscripción con una antelación no menor a 15 días respecto de la fecha de apertura de la convocatoria.",
 "g2": "Los postulantes se inscriben y presentan la documentación del Anexo II: DNI, residencia, libre deuda, certificados de HIPARSA, IPPV y de la Municipalidad, antecedentes penales, REDAM, CUD (si corresponde), ingresos y dos declaraciones juradas. Requisitos clave: mayor de edad, ingresos propios, 5 años de residencia en Sierra Grande y no tener inmueble ni beneficio habitacional vigente.",
 "g3": "La Comisión (3 representantes del Ejecutivo y 2 concejales) analiza la documentación y dictamina si el postulante cumple los requisitos y queda habilitado.",
 "g4": "Solo participan del sorteo los postulantes que la Comisión dictaminó como habilitados.",
 "g5": "El Ejecutivo fija fecha, hora y lugar del sorteo y lo difunde con al menos 3 días hábiles de anticipación.",
 "g6": "Primero se sortea entre los habilitados del cupo institucional (personal en servicio activo de Salud Pública, Bomberos Voluntarios y Fuerzas de Seguridad, con residencia en la localidad) para adjudicar las 3 parcelas reservadas. Si faltan postulantes aptos, las parcelas remanentes pasan al sorteo general.",
 "g7": "Quienes no resultaron beneficiados en el sorteo del cupo se incorporan automáticamente al sorteo general, en igualdad de condiciones con el resto. El sorteo es público, con autoridades del Ejecutivo y los concejales designados, y deja una lista de suplentes por orden de prelación.",
 "c1": "La Municipalidad notifica en forma fehaciente al adjudicatario. Desde esa notificación corre el plazo para firmar y pagar.",
 "c2": "El adjudicatario debe presentarse a firmar el convenio y pagar según la modalidad elegida dentro de los 5 días hábiles. Vencido el plazo sin cumplimiento, la adjudicación se tiene por decaída.",
 "c3": "Se firma el convenio de ocupación provisoria y se paga: contado; 50 % al firmar y saldo en 2 cuotas iguales, mensuales y consecutivas; o 50 % al firmar y saldo en 6 cuotas, con la tasa de cartera activa del Banco de la Nación Argentina sobre el saldo.",
 "c4": "La parcela se adjudica al siguiente postulante de la lista de suplentes, por orden de prelación. La regla se repite sucesivamente si el convocado tampoco cumple.",
 "f1": "Como mínimo el 50 % de lo recaudado por la venta de los lotes se destina a las obras de energía eléctrica y agua potable del mismo loteo. La norma no dice qué se hace con el resto.",
 "excl": "Cualquier inconsistencia entre lo declarado, la documentación y los registros consultados es causal de exclusión, previa verificación de la Comisión Evaluadora.",
}


FICHA = dict(
 norma="Ordenanza 1786/2026: loteo puntual de la Manzana 555 (B° 25 de Mayo)",
 ambito="Un loteo: 26 parcelas urbanas con destino a vivienda única",
 sancion="Sancionada el 30/10/2026 · Decreto 618/26 (02/11/2026)",
 vias="Sorteo público (20 parcelas, por diferencia), licitación pública (5 lotes) y venta directa excepcional (1 lote)",
 registro="No hay registro permanente: inscripción por llamado, difundido con al menos 15 días",
 residencia="5 años de residencia efectiva e inmediata anterior en la localidad",
 ingresos="Se exigen ingresos propios (dependencia, monotributo o independiente); sin mínimo ni tope",
 seleccion="Sorteo público sin puntaje, con sorteo previo del cupo institucional y lista de suplentes",
 evaluacion="Comisión Evaluadora (3 del Ejecutivo y 2 concejales): solo dictamina la habilitación",
 impugnacion="No previstas en la norma",
 plazo_pago="5 días hábiles desde la notificación fehaciente",
 pago="Contado; 50 % al firmar y 2 cuotas; o 50 % y 6 cuotas con tasa de cartera activa del Banco Nación",
 obra="No fijados",
 transferencia="No prevista",
 caducidad="Solo por no firmar ni pagar en 5 días hábiles (pasa al siguiente suplente)",
 escrituracion="No regulada: la norma habla de convenio de ocupación provisoria",
 fondos="Mínimo 50 % a energía eléctrica y agua potable del mismo loteo",
 cupos="3 parcelas para personal de Salud Pública, Bomberos Voluntarios y Fuerzas de Seguridad",
 diferenciacion="Sin escala por ingreso: mismo valor (Ord. 1700/2025) y opciones de pago para todos; licitación para lotes singulares",
)
