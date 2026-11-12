"""
Contraste automático entre la planilla transcrita a mano (metricas_entrenamiento.xlsx)
y las fuentes originales del entrenamiento de las cuatro ejecuciones (v1 a v4).

Fuentes contrastadas:
  - Salida de la celda de entrenamiento guardada en cada notebook (v1 a v4).
  - Historial por época que guardó el propio notebook en CSV (solo v3 y v4; la v1
    y la v2 no lo guardaron).

Por qué: la transcripción se verificó solo visualmente, y la verificación visual
es el método menos confiable para detectar errores de transcripción (Barchard y
Pace, 2011, Computers in Human Behavior, 27(5), 1834-1839). Este script hace una
segunda lectura independiente y automática de las fuentes originales, en la línea
de la doble entrada que esos autores recomiendan.

Alcance: Colab guarda en el .ipynb solo la salida de la última sesión de cada
celda. Las épocas de sesiones anteriores a una reanudación no quedan en el
notebook y se informan como "no disponibles" (no como error). En la v3 y la v4
el historial CSV cubre todas las épocas.

Precisión: cada valor se compara con los decimales con que lo muestra la fuente
menos precisa (el notebook imprime el PSNR con 2 decimales y la pérdida con 4 en
la v1 y la v2 y con 6 en la v3 y la v4; la planilla tiene el PSNR con 2).

El script puede guardarse en cualquier carpeta (por ejemplo, Descargas en el
disco D). Las rutas de entrada están fijas respecto de la carpeta local del
repositorio, definida en RAIZ_REPO.

Uso (local, sin GPU), desde la carpeta donde se guardó:
    python verificar_planillas.py

Salida: un resumen por fuente en la consola y verificacion_planillas.csv, con una
fila por época y fuente, en la misma carpeta que este script.

Requisitos: Python 3.9 o superior, pandas y openpyxl.
"""

import csv
import json
import os
import re
import sys

import pandas as pd

# --- Rutas fijas dentro del repositorio ---------------------------------------
CARPETA_SCRIPT = os.path.dirname(os.path.abspath(__file__))
RAIZ_REPO = r"D:\repositorio para subir a github"   # carpeta local del repositorio

ENTR = os.path.join(RAIZ_REPO, "2_entrenamiento")
RUTA_XLSX = os.path.join(ENTR, "historial", "metricas_entrenamiento.xlsx")
NOTEBOOKS = {   # (ejecución, variante) -> ruta del notebook
    (v, var): os.path.join(ENTR, "notebooks", v, f"TT2_{'SF' if var == '1f' else 'MF'}_{v.upper()}.ipynb")
    for v in ("v1", "v2", "v3", "v4") for var in ("1f", "4f")
}
HISTORIALES = {  # (ejecución, variante) -> historial CSV guardado por el notebook (solo v3 y v4)
    (v, var): os.path.join(ENTR, "historial", v, f"historial_{'1frame' if var == '1f' else '4frame'}_{v}.csv")
    for v in ("v3", "v4") for var in ("1f", "4f")
}
RUTA_CSV_SALIDA = os.path.join(CARPETA_SCRIPT, "verificacion_planillas.csv")

# Línea típica: "Epoch 15: train_loss=0.0004, val_PSNR=36.09 dB" o "Epoch 15: lr=1e-03, train_loss=0.000412, val_PSNR=36.09 dB | ..."
PATRON_EPOCA = re.compile(r"Epoch\s+(\d+)\s*:(.*)")
PATRON_LOSS = re.compile(r"train_loss\s*=\s*([0-9.eE+-]+)")
PATRON_PSNR = re.compile(r"val_PSNR\s*=\s*([0-9.]+)")
PATRON_REANUDA = re.compile(r"(Reanudando|Checkpoint válido encontrado)[^\n]*")


def decimales(texto):
    """Número de decimales con que se escribió un número (None si está en notación científica)."""
    if texto is None or "e" in texto.lower():
        return None
    return len(texto.split(".")[1]) if "." in texto else 0


def iguales(a, b, dec):
    """Compara a y b redondeados a dec decimales (o con tolerancia relativa si dec es None)."""
    if a is None or b is None:
        return True
    if dec is None:
        return abs(a - b) <= 1e-6 * max(abs(a), abs(b), 1e-12) + 1e-12
    return abs(round(a, dec) - round(b, dec)) < 10 ** (-dec) / 2 + 1e-12


# --- Lectura de fuentes ---------------------------------------------------------
def desde_notebook(ruta):
    """{época: (loss, psnr, decimales_loss, decimales_psnr)}, épocas repetidas y avisos de reanudación."""
    nb = json.load(open(ruta, encoding="utf-8"))
    texto = ""
    for celda in nb["cells"]:
        if celda.get("cell_type") != "code":
            continue
        for salida in celda.get("outputs", []):
            t = salida.get("text")
            if t is None and "data" in salida:
                t = salida["data"].get("text/plain")
            if t:
                texto += "".join(t) if isinstance(t, list) else t
    epocas, duplicadas = {}, []
    for linea in texto.splitlines():
        m = PATRON_EPOCA.search(linea)
        if not m:
            continue
        mp = PATRON_PSNR.search(m.group(2))
        if not mp:
            continue
        ml = PATRON_LOSS.search(m.group(2))
        e = int(m.group(1))
        if e in epocas:
            duplicadas.append(e)      # se conserva la última aparición
        sl = ml.group(1) if ml else None
        epocas[e] = (float(sl) if sl else None, float(mp.group(1)), decimales(sl), decimales(mp.group(1)))
    avisos = [r.group(0).strip() for r in PATRON_REANUDA.finditer(texto)]
    return epocas, duplicadas, avisos


def desde_historial(ruta):
    """{época: (loss, psnr, None, None)} desde el CSV del notebook (precisión completa)."""
    d = pd.read_csv(ruta)
    col = {c.lower(): c for c in d.columns}
    c_ep = next(col[k] for k in col if k in ("epoch", "epoca", "época"))
    c_ps = next(col[k] for k in col if "psnr" in k and "val" in k)
    c_lo = next((col[k] for k in col if "train_loss" in k), None)
    return {int(f[c_ep]): (float(f[c_lo]) if c_lo else None, float(f[c_ps]), None, None) for _, f in d.iterrows()}


def desde_planilla(ejecucion, var):
    """{época: (loss, psnr)} desde la hoja 'Entr vX' (época, loss y PSNR de 1f y 4f)."""
    d = pd.read_excel(RUTA_XLSX, sheet_name=f"Entr {ejecucion}", header=None).iloc[2:, :5]
    d.columns = ["epoca", "loss_1f", "psnr_1f", "loss_4f", "psnr_4f"]
    d = d[pd.to_numeric(d["epoca"], errors="coerce").notna()]
    out = {}
    for _, fila in d.iterrows():
        p = pd.to_numeric(fila[f"psnr_{var}"], errors="coerce")
        if pd.isna(p):
            continue
        l = pd.to_numeric(fila[f"loss_{var}"], errors="coerce")
        out[int(fila["epoca"])] = (None if pd.isna(l) else float(l), float(p))
    return out


# --- Contraste --------------------------------------------------------------------
def contrastar(ejecucion, var, fuente, epocas_fuente, filas_csv, avisos=(), duplicadas=()):
    xl = desde_planilla(ejecucion, var)
    coinciden, difieren, no_disp = 0, [], []
    for e in sorted(xl):
        lx, px = xl[e]
        if e not in epocas_fuente:
            no_disp.append(e)
            filas_csv.append([ejecucion, var, fuente, e, lx, px, "", "", "no disponible en la fuente"])
            continue
        ln, pn, dl, dp = epocas_fuente[e]
        # Planilla: PSNR con 2 decimales. Pérdida: se usa la precisión de la fuente si es menor que la de la planilla.
        ok_p = iguales(px, pn, 2 if dp is None else min(2, dp))
        ok_l = iguales(lx, ln, 6 if dl is None else min(6, dl))
        estado = "coincide" if (ok_p and ok_l) else "DIFIERE"
        if estado == "coincide":
            coinciden += 1
        else:
            difieren.append((e, (lx, px), (ln, pn)))
        filas_csv.append([ejecucion, var, fuente, e, lx, px, ln, pn, estado])
    solo_fuente = sorted(set(epocas_fuente) - set(xl))

    nombre_var = "control" if var == "1f" else "cuatro cuadros"
    print(f"\n=== {ejecucion}, {nombre_var} — {fuente} ===")
    for a in avisos:
        print(f"  Aviso del notebook: {a}")
    print(f"  Épocas en la planilla: {len(xl)} | en la fuente: {len(epocas_fuente)}")
    print(f"  Coinciden: {coinciden} | difieren: {len(difieren)} | no disponibles en la fuente: {len(no_disp)}"
          + (f" (épocas {no_disp[0]} a {no_disp[-1]})" if no_disp else ""))
    for e, x, n in difieren:
        print(f"    DIFIERE época {e}: planilla loss={x[0]} PSNR={x[1]} | fuente loss={n[0]} PSNR={n[1]}")
    if solo_fuente:
        print(f"  Épocas en la fuente que no están en la planilla: {solo_fuente}")
    if duplicadas:
        print(f"  Épocas impresas más de una vez (se usó la última): {sorted(set(duplicadas))}")
    return coinciden, len(difieren), len(no_disp)


def main():
    if not os.path.exists(RUTA_XLSX):
        print(f"[Error] No se encontró la planilla: {RUTA_XLSX}")
        print("        Revise RAIZ_REPO al inicio del script.")
        sys.exit(1)
    print(f"Raíz del repositorio: {RAIZ_REPO}")
    filas, resumen = [], []
    for (ejec, var), ruta in NOTEBOOKS.items():
        if not os.path.exists(ruta):
            print(f"\n[Aviso] No se encontró {os.path.relpath(ruta, RAIZ_REPO)}; se omite.")
        else:
            ep, dup, av = desde_notebook(ruta)
            r = contrastar(ejec, var, "salida del notebook", ep, filas, av, dup)
            resumen.append((ejec, var, "notebook", *r))
        if (ejec, var) in HISTORIALES:
            rh = HISTORIALES[(ejec, var)]
            if not os.path.exists(rh):
                print(f"\n[Aviso] No se encontró {os.path.relpath(rh, RAIZ_REPO)}; se omite.")
            else:
                r = contrastar(ejec, var, "historial CSV", desde_historial(rh), filas)
                resumen.append((ejec, var, "historial CSV", *r))

    print("\n=== RESUMEN ===")
    print(f"  {'Ejec.':6s}{'Variante':16s}{'Fuente':16s}{'Coinciden':>10s}{'Difieren':>10s}{'No disp.':>10s}")
    for ejec, var, fuente, c, d, n in resumen:
        print(f"  {ejec:6s}{'control' if var == '1f' else 'cuatro cuadros':16s}{fuente:16s}{c:10d}{d:10d}{n:10d}")
    tot = [sum(x[i] for x in resumen) for i in (3, 4, 5)]
    print(f"\nTOTAL: {tot[0]} contrastes coinciden, {tot[1]} difieren, {tot[2]} no se pueden contrastar (sin fuente guardada).")
    with open(RUTA_CSV_SALIDA, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["ejecucion", "variante", "fuente", "epoca", "loss_planilla", "psnr_planilla",
                    "loss_fuente", "psnr_fuente", "estado"])
        w.writerows(filas)
    print(f"Guardado: {RUTA_CSV_SALIDA}")


if __name__ == "__main__":
    main()