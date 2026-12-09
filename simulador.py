#!/usr/bin/env python3
"""Simulador del Fondo Fiduciario de Suelo y Hábitat (Ord. 7446).
Uso:  python simulador.py [mis_parametros.json]
Todo en HMJ (haber mínimo jubilatorio): no hace falta cargar pesos.
Tasas = reales anuales (el ajuste UTR/UVA se supone ya incorporado en el valor).
Genera public/parametros.json y public/simulacion.json (los usa simulador.html).
VALORES POR DEFECTO = PLACEHOLDERS: reemplazar con datos reales.
"""
import json, sys
from pathlib import Path

OUT = Path(__file__).parent / "public"

DEFAULT = dict(
    lotes=100, costo_lote_hmj=40, tasa_fondo=0.05,
    tramos=[
        dict(nombre="1 · hasta 1 HMJ", ingreso=0.8, share=0.35, factor=0.5, plazo=180, tasa=0.00, mora=0.12, tope=0.15),
        dict(nombre="2 · 1 a 2 HMJ", ingreso=1.5, share=0.25, factor=0.8, plazo=144, tasa=0.02, mora=0.08, tope=0.20),
        dict(nombre="3 · 2 a 4 HMJ", ingreso=3.0, share=0.30, factor=1.0, plazo=120, tasa=0.06, mora=0.05, tope=0.25),
        dict(nombre="4 · más de 4 / comercial", ingreso=8.0, share=0.10, factor=2.5, plazo=36, tasa=0.10, mora=0.02, tope=None),
    ],
)

def mensual(r):
    return (1 + r) ** (1 / 12) - 1

def cuota(precio, tasa, n):
    m = mensual(tasa)
    return precio / n if m == 0 else precio * m / (1 - (1 + m) ** -n)

def vp_cuotas(c, d, n):
    m = mensual(d)
    return c * n if m == 0 else c * (1 - (1 + m) ** -n) / m

def simular(P):
    costo, d, N = P["costo_lote_hmj"], P["tasa_fondo"], P["lotes"]
    filas = []
    for t in P["tramos"]:
        n_i = N * t["share"]
        precio = costo * t["factor"]
        c = cuota(precio, t["tasa"], t["plazo"])
        vp = vp_cuotas(c, d, t["plazo"]) * (1 - t["mora"])
        ratio = c / t["ingreso"]
        filas.append(dict(nombre=t["nombre"], lotes=n_i, precio=precio, cuota=c, cuota_ingreso=ratio,
                          alerta=t["tope"] is not None and ratio > t["tope"],
                          subsidio_lote=costo - vp, resultado=n_i * (vp - costo)))
    total = sum(f["resultado"] for f in filas)
    # factor de equilibrio del último tramo (el resultado es lineal en ese factor)
    L = P["tramos"][-1]
    k = vp_cuotas(cuota(costo, L["tasa"], L["plazo"]), d, L["plazo"]) * (1 - L["mora"])
    n4 = N * L["share"]
    f_eq = (costo - (total - filas[-1]["resultado"]) / n4) / k if n4 and k else None
    # caja acumulada (HMJ reales, sin descontar): inversión en mes 0, cuotas cobradas después
    maxm = max(t["plazo"] for t in P["tramos"])
    acum, serie, payback = -N * costo, [(0, -N * costo)], None
    for m in range(1, maxm + 1):
        acum += sum(N * t["share"] * (1 - t["mora"]) * cuota(costo * t["factor"], t["tasa"], t["plazo"])
                    for t in P["tramos"] if m <= t["plazo"])
        if payback is None and acum >= 0:
            payback = m
        if m % 12 == 0 or m == maxm:
            serie.append((m, acum))
    sub = sum(max(f["resultado"] * -1, 0) for f in filas)
    return dict(tramos=filas, resultado_total=total, subsidio_total=sub,
                factor_equilibrio=f_eq, payback_mes=payback, serie=serie)

def main():
    P = json.load(open(sys.argv[1], encoding="utf-8")) if len(sys.argv) > 1 else DEFAULT
    R = simular(P)
    OUT.mkdir(exist_ok=True)
    (OUT / "parametros.json").write_text(json.dumps(DEFAULT, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "simulacion.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{'Tramo':26}{'Lotes':>6}{'Precio':>8}{'Cuota':>8}{'C/Ing':>7}{'Subs/lote':>10}{'Result.':>9}")
    for f in R["tramos"]:
        print(f"{f['nombre']:26}{f['lotes']:6.0f}{f['precio']:8.1f}{f['cuota']:8.3f}{f['cuota_ingreso']*100:6.1f}%"
              f"{f['subsidio_lote']:10.1f}{f['resultado']:9.0f}" + ("  !" if f["alerta"] else ""))
    print(f"\nResultado del fondo (VP, HMJ): {R['resultado_total']:.0f}")
    if R["factor_equilibrio"]:
        print(f"Factor del último tramo para equilibrar: {R['factor_equilibrio']:.2f}")
    print("Recupero de la inversión (mes):", R["payback_mes"] or "no recupera en el horizonte")

if __name__ == "__main__":
    main()
