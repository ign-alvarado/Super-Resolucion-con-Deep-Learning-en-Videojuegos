"""
Cuantifica la diferencia de halo del efecto glow (resplandor) entre las
capturas de baja resolución y el ground truth, para los objetos emisivos de
la escena 3d_primitives.tscn (demo Tonemapping and Color Correction, de Godot).

En las capturas de este experimento se observó que el glow de Godot produce
un halo más ancho a 540p que a 2160p. Este script mide la diferencia de
luminancia en una banda alrededor de la región emisiva y la compara con la
diferencia media de toda la imagen. Si la diferencia se concentra en la
banda, el error es compatible con un halo distinto y no con una discrepancia
general entre las imágenes. El script no demuestra por sí solo la causa del
efecto: es una medida de concentración del error.

Procedimiento:
  1. Reduce el ground truth (2160p) a la resolución de la captura con TAA
     (540p) con filtro de Lanczos.
  2. Calcula la luma de las tres imágenes aplicando los coeficientes de la
     norma Rec. 709 sobre los valores sRGB de 8 bits, sin linealizar.
  3. Aísla la región emisiva con umbrales de color y brillo y conserva la
     región conectada más grande. En esta escena la esfera y el cubo
     emisivos comparten color y se tocan, por lo que forman una sola región.
  4. Construye una banda alrededor de la región por dilatación morfológica
     (conectividad en cruz), excluyendo la propia región. La banda incluye
     cualquier píxel vecino: fondo, suelo u otros objetos.
  5. Compara la diferencia media de luminancia de cada captura de 540p con
     el ground truth, dentro de la banda y en toda la imagen, y calcula el
     perfil radial de luminancia según la distancia a la región emisiva.
  6. Si scikit-image está instalado, calcula además el PSNR y el SSIM
     globales sobre la luminancia.

Salidas (en la carpeta indicada con --out):
  * reporte_halo.txt        métricas del análisis
  * heatmap_diferencias.png recorte de la región emisiva y mapas de diferencia
  * perfil_radial_halo.png  luminancia media según la distancia a la región

Uso:
    python analizar_halo_bloom.py gt.png taa540p.png frame1.png [--out carpeta] [--dilate 25]
"""

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import matplotlib
matplotlib.use("Agg")  # backend sin ventana: las figuras se guardan directamente en archivo
import matplotlib.pyplot as plt


def lum(im: Image.Image) -> np.ndarray:
    """
    Luma de una imagen RGB (valores de 0 a 255): coeficientes de Rec. 709
    aplicados directamente sobre los valores sRGB, sin linealizar la
    codificación. No es luminancia física lineal.
    """
    a = np.asarray(im).astype(np.float32)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def detect_emissive_mask(rgb: np.ndarray) -> np.ndarray:
    """
    Devuelve una máscara booleana con la región emisiva de la escena.

    Los objetos emisivos son de color crema muy brillante: se seleccionan los
    píxeles de luma alta, con rojo y verde altos y un tono cálido (rojo mayor
    que azul). De las regiones conectadas resultantes se conserva solo la más
    grande, para descartar reflejos o píxeles aislados que cumplan el umbral.
    En esta escena la esfera y el cubo emisivos comparten color y se tocan, así
    que se detectan como una sola región. Los umbrales están ajustados a esta
    escena en particular.
    """
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum_img = 0.2126 * R + 0.7152 * G + 0.0722 * B
    mask = (lum_img > 190) & (R > 180) & (G > 170) & ((R.astype(int) - B.astype(int)) > 10)
    # Etiqueta cada región conectada de la máscara y conserva la de mayor área.
    lbl, n = ndimage.label(mask)
    if n == 0:
        raise RuntimeError("No se detecto el objeto emisivo, ajusta los umbrales.")
    sizes = ndimage.sum(mask, lbl, range(1, n + 1))
    biggest = np.argmax(sizes) + 1
    return lbl == biggest


def halo_band(mask: np.ndarray, dilate_px: int = 25) -> np.ndarray:
    """
    Banda alrededor de la región emisiva: la máscara dilatada ``dilate_px``
    veces menos la máscara original.

    La dilatación usa el elemento estructurante por defecto de SciPy
    (conectividad en cruz), por lo que la banda alcanza ``dilate_px`` píxeles
    en horizontal y vertical, pero menos en las diagonales (forma romboidal,
    no circular). Incluye cualquier píxel vecino a la región (halo, fondo,
    suelo u otros objetos), no solo el halo.
    """
    dilated = ndimage.binary_dilation(mask, iterations=dilate_px)
    return dilated & (~mask)


def radial_profile(L: np.ndarray, mask: np.ndarray, max_r: int = 60):
    """
    Luminancia media según la distancia, en píxeles enteros, a la región
    emisiva, desde 0 hasta ``max_r`` - 1.

    La distancia es la euclidiana desde cada píxel hasta el píxel más cercano
    de la región, truncada a entero. El intervalo 0 contiene los píxeles de la
    propia región (su interior completo, no solo el borde), y los siguientes
    son anillos exteriores de 1 px que incluyen cualquier píxel a esa
    distancia (halo, fondo, suelo u otros objetos). Los intervalos sin
    píxeles se registran como NaN.
    """
    dist = ndimage.distance_transform_edt(~mask)
    dist_int = dist.astype(int)
    profile = []
    for r in range(0, max_r):
        band = (dist_int == r)
        if band.sum() == 0:
            profile.append(np.nan)
        else:
            profile.append(L[band].mean())
    return np.array(profile)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gt", help="Ruta al frame ground truth (alta resolucion, ej. 4K)")
    ap.add_argument("taa", help="Ruta al frame TAA baja resolucion (ej. 540p)")
    ap.add_argument("frame1", help="Ruta al frame n=1 con jitter, sin TAA (misma resolucion que taa)")
    ap.add_argument("--out", default="halo_report", help="Carpeta de salida")
    ap.add_argument("--dilate", type=int, default=25, help="Ancho de la banda de halo en px (a la res. baja)")
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    im_gt_full = Image.open(args.gt).convert("RGB")
    im_taa = Image.open(args.taa).convert("RGB")
    im_f1 = Image.open(args.frame1).convert("RGB")

    if im_taa.size != im_f1.size:
        sys.exit("taa540p y frame1 deben tener la misma resolucion.")

    # Toda la comparación se hace a la resolución de la captura con TAA.
    target_size = im_taa.size  # (ancho, alto)
    im_gt = im_gt_full.resize(target_size, Image.LANCZOS)

    L_gt = lum(im_gt)
    L_taa = lum(im_taa)
    L_f1 = lum(im_f1)

    # La región emisiva se detecta una sola vez, sobre el ground truth ya
    # reducido, y la misma máscara y banda se aplican a las tres imágenes.
    rgb_gt = np.asarray(im_gt)
    mask = detect_emissive_mask(rgb_gt)
    band = halo_band(mask, dilate_px=args.dilate)

    # Diferencias con signo: un valor positivo indica mayor luminancia que el GT.
    diff_taa = L_taa - L_gt
    diff_f1 = L_f1 - L_gt

    mean_diff_taa_band = diff_taa[band].mean()
    mean_diff_f1_band = diff_f1[band].mean()
    mean_diff_taa_global = diff_taa.mean()
    mean_diff_f1_global = diff_f1.mean()

    prof_gt = radial_profile(L_gt, mask, max_r=60)
    prof_taa = radial_profile(L_taa, mask, max_r=60)
    prof_f1 = radial_profile(L_f1, mask, max_r=60)

    # --- Reporte de texto ---
    report_lines = []
    report_lines.append("=== Reporte de analisis de halo/glow ===")
    report_lines.append(f"Resolucion de comparacion: {target_size[0]}x{target_size[1]} (GT reescalado con Lanczos)")
    report_lines.append(f"Pixeles de la region emisiva detectada: {mask.sum()}")
    report_lines.append(f"Pixeles en banda de halo (dilate={args.dilate}px): {band.sum()}")
    report_lines.append("")
    report_lines.append(f"Diferencia media de luminancia (halo) TAA - GT   : {mean_diff_taa_band:+.2f}")
    report_lines.append(f"Diferencia media de luminancia (halo) Frame1 - GT: {mean_diff_f1_band:+.2f}")
    report_lines.append(f"Diferencia media de luminancia (global) TAA - GT   : {mean_diff_taa_global:+.2f}")
    report_lines.append(f"Diferencia media de luminancia (global) Frame1 - GT: {mean_diff_f1_global:+.2f}")
    report_lines.append("")
    # Cuántas veces mayor es la diferencia media de la banda que el valor
    # absoluto de la diferencia media global. El término 1e-6 evita la
    # división por cero si la diferencia global es nula; si es muy cercana a
    # cero, la razón se vuelve inestable.
    ratio_taa = mean_diff_taa_band / (abs(mean_diff_taa_global) + 1e-6)
    ratio_f1 = mean_diff_f1_band / (abs(mean_diff_f1_global) + 1e-6)
    report_lines.append(f"Razon (diff en halo / |diff global|) TAA   : {ratio_taa:.2f}x")
    report_lines.append(f"Razon (diff en halo / |diff global|) Frame1: {ratio_f1:.2f}x")
    report_lines.append("")
    # Criterio de decisión: el valor absoluto de la diferencia en la banda debe
    # superar al doble del valor absoluto de la diferencia global en al menos
    # una de las dos capturas de 540p. El criterio no considera el signo, y no
    # es una prueba estadística.
    if abs(mean_diff_taa_band) > 2 * abs(mean_diff_taa_global) or abs(mean_diff_f1_band) > 2 * abs(mean_diff_f1_global):
        report_lines.append(">> CONCLUSION: La diferencia se concentra en la banda alrededor de la")
        report_lines.append(">> region emisiva (mas del doble de la diferencia global, en valor absoluto).")
        report_lines.append(">> El signo de las diferencias indica si la captura es mas brillante (+)")
        report_lines.append(">> o mas oscura (-) que el GT. Es compatible con un halo distinto, pero")
        report_lines.append(">> el script no demuestra por si solo la causa.")
    else:
        report_lines.append(">> CONCLUSION: La diferencia en la banda no supera el doble de la diferencia")
        report_lines.append(">> global; no se detecta una concentracion del error en el halo.")

    # PSNR y SSIM globales sobre la luminancia, solo si scikit-image está disponible.
    try:
        from skimage.metrics import structural_similarity as ssim
        from skimage.metrics import peak_signal_noise_ratio as psnr
        ssim_taa = ssim(L_gt, L_taa, data_range=255)
        ssim_f1 = ssim(L_gt, L_f1, data_range=255)
        psnr_taa = psnr(L_gt, L_taa, data_range=255)
        psnr_f1 = psnr(L_gt, L_f1, data_range=255)
        report_lines.append("")
        report_lines.append(f"SSIM global TAA vs GT   : {ssim_taa:.4f}")
        report_lines.append(f"SSIM global Frame1 vs GT: {ssim_f1:.4f}")
        report_lines.append(f"PSNR global TAA vs GT   : {psnr_taa:.2f} dB")
        report_lines.append(f"PSNR global Frame1 vs GT: {psnr_f1:.2f} dB")
    except ImportError:
        report_lines.append("\n(scikit-image no instalado: se omite SSIM/PSNR. `pip install scikit-image`)")

    report_txt = "\n".join(report_lines)
    print(report_txt)
    (out_dir / "reporte_halo.txt").write_text(report_txt, encoding="utf-8")

    # --- Figura 1: recorte alrededor de la región emisiva y mapas de diferencia ---
    # El recorte deja 80 px de margen por arriba, 20 px por abajo y 40 px a
    # cada lado de la región, limitado a los bordes de la imagen.
    ys, xs = np.where(mask)
    y0, y1 = max(ys.min() - 80, 0), min(ys.max() + 20, L_gt.shape[0])
    x0, x1 = max(xs.min() - 40, 0), min(xs.max() + 40, L_gt.shape[1])

    fig, axes = plt.subplots(1, 4, figsize=(20, 5))
    axes[0].imshow(np.asarray(im_gt)[y0:y1, x0:x1]); axes[0].set_title("GT (reescalado)"); axes[0].axis("off")
    axes[1].imshow(np.asarray(im_taa)[y0:y1, x0:x1]); axes[1].set_title("TAA baja res"); axes[1].axis("off")
    # Escala de color divergente fija en ±40 niveles de luminancia: rojo indica
    # que la captura es más brillante que el GT, y azul, más oscura.
    im2 = axes[2].imshow(diff_taa[y0:y1, x0:x1], cmap="seismic", vmin=-40, vmax=40)
    axes[2].set_title("Diff TAA - GT"); axes[2].axis("off")
    im3 = axes[3].imshow(diff_f1[y0:y1, x0:x1], cmap="seismic", vmin=-40, vmax=40)
    axes[3].set_title("Diff Frame1 - GT"); axes[3].axis("off")
    plt.colorbar(im2, ax=axes[2], fraction=0.046)
    plt.colorbar(im3, ax=axes[3], fraction=0.046)
    plt.tight_layout()
    fig.savefig(out_dir / "heatmap_diferencias.png", dpi=140)
    plt.close(fig)

    # --- Figura 2: perfil radial de luminancia de las tres imágenes ---
    # En el eje x, 0 corresponde al interior de la región emisiva.
    fig2 = plt.figure(figsize=(7, 5))
    r = np.arange(len(prof_gt))
    plt.plot(r, prof_gt, label="GT")
    plt.plot(r, prof_taa, label="TAA baja res")
    plt.plot(r, prof_f1, label="Frame1 (jitter)")
    plt.xlabel("Distancia a la region emisiva (px, a la resolucion baja; 0 = interior)")
    plt.ylabel("Luminancia promedio")
    plt.title("Perfil radial del halo/glow")
    plt.legend()
    plt.grid(alpha=0.3)
    fig2.savefig(out_dir / "perfil_radial_halo.png", dpi=140)
    plt.close(fig2)

    print(f"\nArchivos generados en: {out_dir.resolve()}")


if __name__ == "__main__":
    main()