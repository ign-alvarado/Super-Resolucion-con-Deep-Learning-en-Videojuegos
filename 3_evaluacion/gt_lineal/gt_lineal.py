"""
gt_lineal.py

Compara el ground truth de 1080p usado en el estudio (reducción 2x2 con filtro
de caja sobre valores sRGB de 8 bits) con un ground truth reducido en valores
lineales (decodificación sRGB -> lineal, promedio 2x2, recodificación a sRGB).

Análisis a posteriori, descriptivo. No modifica ninguna clasificación de H1.

Uso:
    python gt_lineal.py --entrada <carpeta> [--salida <carpeta>] [--modelos <carpeta>]

La carpeta de entrada debe contener, para N = 1, 2, 3:
    eval_escenaN_posicion_1_gt.png        (3840x2160)
    eval_escenaN_posicion_1_gt_1080p.png  (1920x1080, el usado en el estudio)

Salidas:
    gt_lineal_resultados.csv              métricas por escena y por región
    eval_escenaN_posicion_1_gt_1080p_lineal.png
    gt_lineal_modelos_escena03.csv        (solo con --modelos)
"""
import argparse
import csv
import os

import numpy as np
from PIL import Image

# Regiones de interés de la escena 03 (x, y, lado) en píxeles de 1080p,
# según los nombres de los recortes del repositorio (3_evaluacion/regiones).
REGIONES = {
    3: {"r07_esfera_reflejo": (325, 164, 300),
        "r08_cubos_saturados": (1239, 600, 300),
        "r09_esferas_verde_azul": (1368, 419, 300)},
}


def srgb_a_lineal(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lineal_a_srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def caja_2x2(a):
    h, w, ch = a.shape
    return a.reshape(h // 2, 2, w // 2, 2, ch).mean(axis=(1, 3))


def psnr(a, b):
    # Igual que torchmetrics.PeakSignalNoiseRatio(data_range=1.0): MSE sobre todos
    # los canales y píxeles, imágenes en [0, 1].
    mse = np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2)
    return float("inf") if mse == 0 else 10 * np.log10(1.0 / mse)


def a_01(img):
    return np.asarray(img.convert("RGB"), dtype=np.float64) / 255.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entrada", required=True)
    ap.add_argument("--salida", default=".")
    ap.add_argument("--modelos", default=None,
                    help="Carpeta opcional con sr_espcn_{1frame,4frame}_conrot_s{42,43,44}_escena03.png")
    args = ap.parse_args()
    os.makedirs(args.salida, exist_ok=True)

    filas = []
    for n in (1, 2, 3):
        gt4k = Image.open(os.path.join(args.entrada, f"eval_escena{n}_posicion_1_gt.png")).convert("RGB")
        gt_usado = a_01(Image.open(os.path.join(args.entrada, f"eval_escena{n}_posicion_1_gt_1080p.png")))
        assert gt4k.size == (3840, 2160), gt4k.size

        # Verificación previa: el filtro de caja de Pillow sobre sRGB debe reproducir
        # el ground truth usado en el estudio.
        repro = a_01(gt4k.resize((1920, 1080), Image.BOX))
        dif_max_repro = int(np.abs(np.round(repro * 255) - np.round(gt_usado * 255)).max())

        # Reducción en valores lineales.
        x = a_01(gt4k)
        lin = lineal_a_srgb(caja_2x2(srgb_a_lineal(x)))
        lin8 = np.round(lin * 255).astype(np.uint8)
        Image.fromarray(lin8).save(os.path.join(args.salida, f"eval_escena{n}_posicion_1_gt_1080p_lineal.png"))
        lin01 = lin8.astype(np.float64) / 255.0

        def fila(nombre, a, b):
            d = (a - b) * 255.0  # lineal menos usado, en niveles
            return {
                "escena": f"{n:02d}", "zona": nombre,
                "psnr_db": round(float(psnr(a, b)), 2),
                "mae_niveles": round(float(np.abs(d).mean()), 3),
                "dif_max_niveles": int(np.abs(np.round(d)).max()),
                "dif_media_con_signo_niveles": round(float(d.mean()), 3),
                "fraccion_pixeles_distintos": round(float((np.abs(np.round(d)) > 0).any(axis=2).mean()), 4),
                "verif_repro_dif_max": dif_max_repro,
            }

        filas.append(fila("imagen completa", lin01, gt_usado))
        for nombre, (rx, ry, s) in REGIONES.get(n, {}).items():
            filas.append(fila(nombre, lin01[ry:ry + s, rx:rx + s], gt_usado[ry:ry + s, rx:rx + s]))

    ruta = os.path.join(args.salida, "gt_lineal_resultados.csv")
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    for r in filas:
        print(r)

    if args.modelos:
        evaluar_modelos(args.entrada, args.salida, args.modelos)


def evaluar_modelos(entrada, salida, carpeta):
    """Diferencia de PSNR (cuatro cuadros menos un cuadro) en la escena 03, por
    semilla, frente al ground truth usado y frente al reducido en valores lineales.
    Las reconstrucciones son los PNG de 8 bits guardados por los notebooks, por lo
    que el PSNR puede diferir en una centésima del calculado sobre la salida en
    punto flotante."""
    gt_usado = a_01(Image.open(os.path.join(entrada, "eval_escena3_posicion_1_gt_1080p.png")))
    gt_lin = a_01(Image.open(os.path.join(salida, "eval_escena3_posicion_1_gt_1080p_lineal.png")))
    zonas = {"imagen completa": None}
    zonas.update(REGIONES[3])
    filas = []
    for semilla in (42, 43, 44):
        sr = {v: a_01(Image.open(os.path.join(carpeta, f"sr_espcn_{v}_conrot_s{semilla}_escena03.png")))
              for v in ("1frame", "4frame")}
        for zona, rect in zonas.items():
            def recorte(a):
                if rect is None:
                    return a
                x, y, l = rect
                return a[y:y + l, x:x + l]
            fila = {"semilla": semilla, "zona": zona}
            for nombre_gt, gt in (("usado", gt_usado), ("lineal", gt_lin)):
                p1 = psnr(recorte(sr["1frame"]), recorte(gt))
                p4 = psnr(recorte(sr["4frame"]), recorte(gt))
                fila[f"psnr_1cuadro_gt_{nombre_gt}"] = round(float(p1), 3)
                fila[f"psnr_4cuadros_gt_{nombre_gt}"] = round(float(p4), 3)
                fila[f"diferencia_gt_{nombre_gt}"] = round(float(p4 - p1), 3)
            fila["cambio_de_la_diferencia"] = round(fila["diferencia_gt_lineal"] - fila["diferencia_gt_usado"], 3)
            filas.append(fila)
    ruta = os.path.join(salida, "gt_lineal_modelos_escena03.csv")
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    for r in filas:
        print(r)


if __name__ == "__main__":
    main()
