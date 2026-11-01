"""
Genera las copias a 1080p que usan la celda de generacion y evaluación de los notebooks 
a partir de las capturas originales del dataset.

El protocolo de captura guarda el ground truth a 2160p y el baseline con TAA
a 540p, pero las métricas se calculan a 1080p. Este script recorre el dataset
y crea, junto a cada original, una copia a 1920x1080:

  * Ground truth (``*_gt.png``, 3840x2160): se reduce con filtro de caja,
    que asigna a cada píxel de salida el promedio exacto del bloque de 2x2
    píxeles de entrada. El resultado equivale a un supermuestreo de 4x y se
    guarda como ``*_gt_1080p.png``.
  * Baseline TAA (``*_taa540p.png``, 960x540): se amplía con interpolación
    bicúbica y se guarda como ``*_taa540p_1080p.png``.

Los archivos originales no se modifican ni se eliminan.

Uso:
    python procesar_resoluciones.py RUTA_DATASET
    python procesar_resoluciones.py RUTA_DATASET --dry-run
    python procesar_resoluciones.py RUTA_DATASET --overwrite
"""

import argparse
import sys
from pathlib import Path

from PIL import Image

# Resolución de salida de ambas conversiones (ancho, alto).
TARGET_SIZE = (1920, 1080)

# Sufijos que identifican cada tipo de captura y el nombre de su copia a 1080p.
GT_SUFFIX = "_gt"
GT_OUT_SUFFIX = "_gt_1080p"

TAA_SUFFIX = "_taa540p"
TAA_OUT_SUFFIX = "_taa540p_1080p"

IMAGE_EXT = ".png"


def encontrar_archivos(root: Path, suffix: str, ext: str = IMAGE_EXT):
    """
    Devuelve, ordenadas, todas las imágenes bajo ``root`` cuyo nombre (sin
    extensión) termina exactamente en ``suffix``.

    Excluye las copias a 1080p generadas por ejecuciones anteriores, para que
    una segunda ejecución no las vuelva a procesar como si fueran originales.
    """
    encontrados = []
    for path in root.rglob(f"*{suffix}{ext}"):
        stem = path.stem
        if stem.endswith(GT_OUT_SUFFIX) or stem.endswith(TAA_OUT_SUFFIX):
            continue
        # En Windows, rglob no distingue mayúsculas de minúsculas; se confirma
        # que el nombre termine exactamente en el sufijo esperado.
        if stem.endswith(suffix):
            encontrados.append(path)
    return sorted(encontrados)


def procesar_gt(path: Path, dry_run: bool, overwrite: bool) -> Path:
    """
    Reduce un ground truth de 2160p a 1080p con filtro de caja y devuelve la
    ruta del archivo generado.

    Si la imagen no mide 3840x2160 se emite un aviso y se procesa igual, para
    que el problema quede visible sin detener el lote.
    """
    # Reemplaza el sufijo "_gt" por "_gt_1080p" conservando el resto del nombre.
    out_path = path.with_name(path.stem[: -len(GT_SUFFIX)] + GT_OUT_SUFFIX + path.suffix)

    if out_path.exists() and not overwrite:
        print(f"  [SKIP] ya existe: {out_path.name}")
        return out_path

    if dry_run:
        print(f"  [DRY-RUN] GT  {path.name} -> {out_path.name} (BOX, {TARGET_SIZE})")
        return out_path

    with Image.open(path) as img:
        if img.size != (3840, 2160):
            print(f"  [WARN] {path.name} tiene tamaño {img.size}, se esperaba (3840, 2160). "
                  f"Se procesa igual.")
        # Image.BOX promedia los píxeles de entrada que cubren cada píxel de
        # salida; con un factor exacto de 2 es el promedio de bloques de 2x2.
        resultado = img.resize(TARGET_SIZE, resample=Image.BOX)
        resultado.save(out_path)

    print(f"  [OK]   GT  {path.name} -> {out_path.name}")
    return out_path


def procesar_taa(path: Path, dry_run: bool, overwrite: bool) -> Path:
    """
    Amplía una captura con TAA de 540p a 1080p con interpolación bicúbica y
    devuelve la ruta del archivo generado.

    Si la imagen no mide 960x540 se emite un aviso y se procesa igual.
    """
    # Reemplaza el sufijo "_taa540p" por "_taa540p_1080p".
    out_path = path.with_name(path.stem[: -len(TAA_SUFFIX)] + TAA_OUT_SUFFIX + path.suffix)

    if out_path.exists() and not overwrite:
        print(f"  [SKIP] ya existe: {out_path.name}")
        return out_path

    if dry_run:
        print(f"  [DRY-RUN] TAA {path.name} -> {out_path.name} (BICUBIC, {TARGET_SIZE})")
        return out_path

    with Image.open(path) as img:
        if img.size != (960, 540):
            print(f"  [WARN] {path.name} tiene tamaño {img.size}, se esperaba (960, 540). "
                  f"Se procesa igual.")
        # Image.BICUBIC usa el núcleo de convolución cúbica de Keys (a = -0,5),
        # que estima cada píxel nuevo a partir de sus 16 vecinos más cercanos.
        resultado = img.resize(TARGET_SIZE, resample=Image.BICUBIC)
        resultado.save(out_path)

    print(f"  [OK]   TAA {path.name} -> {out_path.name}")
    return out_path


def main():
    parser = argparse.ArgumentParser(
        description="Downsample de GT (box, 2160p->1080p) y upsample de TAA540p "
                    "(bicubic, 540p->1080p) sobre el dataset de captura."
    )
    parser.add_argument(
        "root",
        type=str,
        help="Carpeta raíz del dataset (por ejemplo, la carpeta que contiene "
             "'Entrenamiento' y 'Evaluacion', o cualquier subcarpeta específica).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Muestra qué archivos se procesarían, sin generar ningún archivo nuevo.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Regenera y sobrescribe los archivos de salida aunque ya existan.",
    )
    args = parser.parse_args()

    root = Path(args.root)
    if not root.exists() or not root.is_dir():
        print(f"Error: '{root}' no existe o no es una carpeta.", file=sys.stderr)
        sys.exit(1)

    gt_files = encontrar_archivos(root, GT_SUFFIX)
    taa_files = encontrar_archivos(root, TAA_SUFFIX)

    print(f"Carpeta raíz: {root.resolve()}")
    print(f"Cuadros ground truth encontrados (_gt.png): {len(gt_files)}")
    print(f"Cuadros TAA 540p encontrados (_taa540p.png): {len(taa_files)}")
    print()

    if gt_files:
        print("Procesando ground truth (downsample, filtro de caja, 2160p -> 1080p):")
        for path in gt_files:
            procesar_gt(path, args.dry_run, args.overwrite)
        print()

    if taa_files:
        print("Procesando baseline TAA (upsample, filtro bicúbico, 540p -> 1080p):")
        for path in taa_files:
            procesar_taa(path, args.dry_run, args.overwrite)
        print()

    if not gt_files and not taa_files:
        print("No se encontraron archivos que coincidan con '_gt.png' ni '_taa540p.png' "
              "dentro de la carpeta indicada.")

    print("Listo." if not args.dry_run else "Dry-run finalizado, no se generó ningún archivo.")


if __name__ == "__main__":
    main()
