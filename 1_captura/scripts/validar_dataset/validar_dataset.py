"""
Verifica la completitud, el formato y la consistencia visual del dataset de
captura del TT2.

El dataset se organiza en grupos: cada grupo reúne las imágenes que comparten
escena, posición de cámara y cúpula. Un grupo completo contiene los cuatro
cuadros con jitter (``_frame1`` a ``_frame4``), el ground truth (``_gt``) y,
solo en Evaluacion, la captura con TAA (``_taa540p``). Para cada grupo el
script realiza tres verificaciones:

1. Completitud: que existan todos los archivos esperados del grupo.

2. Formato y resolución: que los cuadros con jitter y la captura con TAA sean
   PNG de 960x540, y el ground truth, PNG de 3840x2160. Las copias a 1080p
   generadas por procesar_resoluciones.py se ignoran, porque no son capturas.

3. Anomalías visuales severas: diferencias de contenido que no pueden
   atribuirse al jitter, al antialiasing ni a la resolución, como un cuadro
   corrupto, negro o perteneciente a otra escena o posición. Se comparan los
   cuatro cuadros entre sí, y el ground truth y la captura con TAA contra el
   promedio de los cuatro cuadros, todo a 960x540, con dos medidas:
     * el error absoluto medio (MAE) en escala de grises, de 0 a 255,
       sensible a cualquier diferencia de contenido o de posición;
     * la similitud coseno entre los histogramas de color, que tolera el
       desplazamiento sub-píxel del jitter y detecta un cambio de contenido.
   Los umbrales se fijan por línea de comandos; los valores por defecto
   señalan solo errores groseros.

Salidas (archivos CSV):
  * reporte_problemas.csv                un problema por fila (puede quedar vacío)
  * reporte_metricas_por_grupo.csv       métricas de cada grupo, haya o no problemas
  * reporte_resumen_escena_cupula.csv    promedio, máximo, mínimo y desviación
                                         estándar por escena, cúpula y conjunto

Uso:
    python validar_dataset.py "RUTA_DATASET"
    python validar_dataset.py "RUTA_DATASET" --reporte reporte.csv
    python validar_dataset.py "RUTA_DATASET" --mae-frame 25 --mae-gt 40
"""

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

FRAME_RES = (960, 540)
GT_RES = (3840, 2160)
EXPECTED_FORMAT = "PNG"

# Expresiones regulares que separan el nombre base del grupo del sufijo que
# identifica el tipo de captura. Nombres esperados:
#   Entrenamiento: train_escenaNN_posicionNN_frameN.png / _gt.png
#   Evaluacion:    eval_escenaN_posicion_N_frameN.png / _gt.png / _taa540p.png
FRAME_RE = re.compile(r"^(?P<base>.+)_frame(?P<n>[1-4])$")
GT_RE = re.compile(r"^(?P<base>.+)_gt$")
TAA_RE = re.compile(r"^(?P<base>.+)_taa540p$")

# Sufijos de las copias a 1080p generadas por procesar_resoluciones.py, que
# este script ignora.
DERIVED_SUFFIXES = ("_gt_1080p", "_taa540p_1080p")


class Grupo:
    """
    Imágenes de un mismo grupo (misma escena, posición y cúpula).

    ``frames`` asocia el número de cuadro (1 a 4) con su ruta. Si un archivo
    no coincide con ningún patrón conocido, se registra en un grupo propio
    bajo la clave "desconocido", para reportarlo como nombre no reconocido.
    """

    def __init__(self, base: str, carpeta: Path, dataset: str):
        self.base = base
        self.carpeta = carpeta
        self.dataset = dataset  # "Entrenamiento", "Evaluacion" o "?" si no se identifica
        self.frames = {}        # número de cuadro (int) -> ruta
        self.gt = None          # ruta del ground truth, si existe
        self.taa = None         # ruta de la captura con TAA, si existe

    @property
    def clave(self):
        return f"{self.dataset}::{self.carpeta}::{self.base}"


def es_derivado(stem: str) -> bool:
    """Indica si el nombre corresponde a una copia a 1080p generada por otro script."""
    return any(stem.endswith(suf) for suf in DERIVED_SUFFIXES)


def detectar_dataset(path: Path, root: Path) -> str:
    """
    Identifica el conjunto (Entrenamiento o Evaluacion) a partir del nombre de
    alguna carpeta de la ruta, sin distinguir mayúsculas y aceptando la tilde.
    Devuelve "?" si ninguna carpeta lo indica.
    """
    try:
        partes = path.relative_to(root).parts
    except ValueError:
        partes = path.parts
    for p in partes:
        low = p.lower()
        if low.startswith("entrenamiento"):
            return "Entrenamiento"
        if low.startswith("evaluacion") or low.startswith("evaluación"):
            return "Evaluacion"
    return "?"


def recolectar_grupos(root: Path):
    """
    Recorre todas las imágenes PNG bajo ``root`` y las agrupa.

    La clave de cada grupo es la tupla (conjunto, carpeta contenedora, nombre
    base sin sufijo). Incluir la carpeta en la clave separa las posiciones de
    cúpulas distintas aunque compartan nombre base.
    """
    grupos = {}

    for path in root.rglob("*.png"):
        stem = path.stem
        if es_derivado(stem):
            continue

        dataset = detectar_dataset(path, root)
        carpeta = path.parent

        m = FRAME_RE.match(stem)
        if m:
            base = m.group("base")
            n = int(m.group("n"))
            clave = (dataset, carpeta, base)
            g = grupos.setdefault(clave, Grupo(base, carpeta, dataset))
            g.frames[n] = path
            continue

        m = GT_RE.match(stem)
        if m:
            base = m.group("base")
            clave = (dataset, carpeta, base)
            g = grupos.setdefault(clave, Grupo(base, carpeta, dataset))
            g.gt = path
            continue

        m = TAA_RE.match(stem)
        if m:
            base = m.group("base")
            clave = (dataset, carpeta, base)
            g = grupos.setdefault(clave, Grupo(base, carpeta, dataset))
            g.taa = path
            continue

        # Un PNG que no coincide con ningún patrón queda en un grupo propio,
        # para que se reporte como nombre de archivo no reconocido.
        clave = (dataset, carpeta, f"__desconocido__::{stem}")
        g = grupos.setdefault(clave, Grupo(stem, carpeta, dataset))
        g.frames["desconocido"] = path

    return grupos


# ---------------------------------------------------------------------------
# Validación de completitud y formato
# ---------------------------------------------------------------------------

def validar_completitud_formato(grupo: Grupo, exigir_taa_en: set) -> list:
    """
    Verifica que el grupo tenga todos sus archivos y que cada imagen tenga el
    formato y la resolución esperados. Devuelve la lista de problemas
    encontrados, como textos descriptivos.

    ``exigir_taa_en`` indica en qué conjuntos es obligatoria la captura con
    TAA. Su presencia en otro conjunto se informa como nota, no como error.
    """
    problemas = []

    if any(isinstance(k, str) for k in grupo.frames.keys()):
        problemas.append(f"Archivo con nombre no reconocido: {grupo.frames['desconocido'].name}")
        return problemas  # un archivo sin grupo reconocible no admite más verificaciones

    faltantes_frames = [n for n in (1, 2, 3, 4) if n not in grupo.frames]
    if faltantes_frames:
        problemas.append(f"Faltan frames con jitter: {faltantes_frames}")

    if grupo.gt is None:
        problemas.append("Falta el cuadro ground truth (_gt).")

    if grupo.dataset in exigir_taa_en and grupo.taa is None:
        problemas.append("Falta el cuadro TAA 540p (_taa540p), requerido en Evaluacion.")
    if grupo.dataset not in exigir_taa_en and grupo.taa is not None:
        # No es un error: se informa porque el entrenamiento no usa la captura con TAA.
        problemas.append("NOTA: se encontró _taa540p en un grupo de Entrenamiento (no requerido).")

    def check_imagen(path: Path, res_esperada, etiqueta):
        # Abre la imagen para leer su formato y tamaño; un archivo que no puede
        # abrirse se registra como problema en lugar de detener la validación.
        try:
            with Image.open(path) as img:
                if img.format != EXPECTED_FORMAT:
                    problemas.append(
                        f"{etiqueta}: formato '{img.format}' distinto de {EXPECTED_FORMAT} ({path.name})."
                    )
                if img.size != res_esperada:
                    problemas.append(
                        f"{etiqueta}: resolución {img.size} distinta de la esperada "
                        f"{res_esperada} ({path.name})."
                    )
        except Exception as e:
            problemas.append(f"{etiqueta}: no se pudo abrir '{path.name}' ({e}).")

    for n, path in grupo.frames.items():
        if isinstance(n, int):
            check_imagen(path, FRAME_RES, f"frame{n}")
    if grupo.gt is not None:
        check_imagen(grupo.gt, GT_RES, "gt")
    if grupo.taa is not None:
        check_imagen(grupo.taa, FRAME_RES, "taa540p")

    return problemas


# ---------------------------------------------------------------------------
# Validación de anomalías visuales
# ---------------------------------------------------------------------------

def cargar_como_array(path: Path, resize_a=None):
    """
    Carga una imagen como arreglo RGB de punto flotante (valores de 0 a 255).

    Si se indica ``resize_a``, la imagen se reescala a ese tamaño: con filtro
    de caja cuando se reduce (el ground truth de 2160p) y con interpolación
    bicúbica cuando se amplía.
    """
    with Image.open(path) as img:
        img = img.convert("RGB")
        if resize_a is not None and img.size != resize_a:
            img = img.resize(resize_a, resample=Image.BOX if img.size[0] > resize_a[0] else Image.BICUBIC)
        return np.asarray(img, dtype=np.float32)


def mae_gris(a: np.ndarray, b: np.ndarray) -> float:
    """
    Error absoluto medio entre dos imágenes RGB, en escala de 0 a 255.
    Cada imagen se convierte a gris promediando sus tres canales.
    """
    ga = a.mean(axis=2)
    gb = b.mean(axis=2)
    return float(np.abs(ga - gb).mean())


def hist_correlacion(a: np.ndarray, b: np.ndarray, bins: int = 32) -> float:
    """
    Similitud coseno entre los histogramas de color de dos imágenes.

    Se calcula un histograma de ``bins`` intervalos por canal, se concatenan
    los tres canales en un solo vector y se normaliza cada vector a suma 1.
    El resultado va de 0 a 1, y vale 1 cuando ambas imágenes tienen la misma
    distribución de colores. Como el histograma no depende de la posición de
    los píxeles, la medida tolera el desplazamiento del jitter y reacciona a
    un cambio real de contenido.
    """
    hists_a = []
    hists_b = []
    for c in range(3):
        ha, _ = np.histogram(a[..., c], bins=bins, range=(0, 255))
        hb, _ = np.histogram(b[..., c], bins=bins, range=(0, 255))
        hists_a.append(ha.astype(np.float64))
        hists_b.append(hb.astype(np.float64))
    ha = np.concatenate(hists_a)
    hb = np.concatenate(hists_b)
    ha = ha / (ha.sum() + 1e-8)
    hb = hb / (hb.sum() + 1e-8)
    # Producto escalar dividido por el producto de las normas.
    num = float((ha * hb).sum())
    den = float(np.sqrt((ha ** 2).sum()) * np.sqrt((hb ** 2).sum())) + 1e-8
    return num / den


def validar_anomalias(grupo: Grupo, umbral_mae_frame: float, umbral_mae_gt: float,
                       umbral_hist: float) -> tuple:
    """
    Busca anomalías visuales en un grupo.

    Compara los cuadros con jitter entre sí, y el ground truth y la captura
    con TAA contra el promedio de los cuadros. Devuelve una tupla con:
      * la lista de problemas detectados, como textos descriptivos;
      * un diccionario con todas las métricas calculadas, haya o no
        anomalía, para dejar registro cuantitativo también de los grupos
        sin problemas.
    """
    problemas = []
    metricas = {
        "frame_mae_max": None,      # mayor MAE entre pares de frames del grupo
        "frame_mae_prom": None,     # MAE promedio entre todos los pares de frames
        "frame_hist_min": None,     # menor correlación de histograma entre pares de frames
        "gt_mae": None,             # MAE del GT vs promedio de frames
        "gt_hist": None,            # correlación de histograma GT vs promedio de frames
        "taa_mae": None,            # MAE del TAA540p vs promedio de frames
        "taa_hist": None,           # correlación de histograma TAA540p vs promedio de frames
    }

    frames_validos = {n: p for n, p in grupo.frames.items() if isinstance(n, int)}
    if len(frames_validos) < 2:
        return problemas, metricas  # se necesitan al menos dos cuadros para comparar

    arrays = {}
    for n, path in sorted(frames_validos.items()):
        try:
            # Se reescala a 960x540 aunque el cuadro tenga otra resolución,
            # para que la comparación siga siendo posible. Una resolución
            # incorrecta ya se reporta en validar_completitud_formato.
            arrays[n] = cargar_como_array(path, resize_a=FRAME_RES)
        except Exception as e:
            problemas.append(f"No se pudo cargar frame{n} para análisis visual ({e}).")

    if len(arrays) < 2:
        return problemas, metricas

    # --- Cuadros con jitter comparados entre sí, por pares ---
    ns = sorted(arrays.keys())
    mae_matrix = {}
    for i, n1 in enumerate(ns):
        for n2 in ns[i + 1:]:
            m = mae_gris(arrays[n1], arrays[n2])
            h = hist_correlacion(arrays[n1], arrays[n2])
            mae_matrix[(n1, n2)] = (m, h)

    if mae_matrix:
        pares_m = [m for (m, h) in mae_matrix.values()]
        pares_h = [h for (m, h) in mae_matrix.values()]
        metricas["frame_mae_max"] = max(pares_m)
        metricas["frame_mae_prom"] = sum(pares_m) / len(pares_m)
        metricas["frame_hist_min"] = min(pares_h)

    # MAE promedio de cada cuadro frente a los demás. Para señalar un cuadro
    # anómalo se compara ese valor con la mediana del grupo y no con un
    # umbral fijo: si un solo cuadro está corrupto, eleva el MAE promedio de
    # todos los demás, pero la mediana sigue representando a los cuadros
    # correctos y solo el anómalo se aparta de ella.
    mae_promedio_por_frame = {}
    for n in ns:
        vals = [m for (a, b), (m, h) in mae_matrix.items() if n in (a, b)]
        mae_promedio_por_frame[n] = sum(vals) / len(vals)

    if len(ns) >= 3:
        mediana_grupo = float(np.median(list(mae_promedio_por_frame.values())))
        for n, mae_n in mae_promedio_por_frame.items():
            # Se señala el cuadro si supera el umbral absoluto y además es más
            # de 1,5 veces la mediana del grupo (con un mínimo de 1,0 para
            # evitar falsos positivos cuando la mediana es casi cero).
            if mae_n > umbral_mae_frame and mae_n > 1.5 * max(mediana_grupo, 1.0):
                problemas.append(
                    f"frame{n} difiere fuertemente del resto de frames del grupo "
                    f"(MAE promedio={mae_n:.1f}, mediana del grupo={mediana_grupo:.1f}, "
                    f"umbral={umbral_mae_frame}). Posible frame corrupto, negro, o de "
                    f"escena/posición equivocada."
                )
    else:
        # Con solo dos cuadros no puede saberse cuál es el anómalo; se
        # reporta el par si supera el umbral.
        for (n1, n2), (m, h) in mae_matrix.items():
            if m > umbral_mae_frame:
                problemas.append(
                    f"frame{n1} y frame{n2} difieren fuertemente entre sí "
                    f"(MAE={m:.1f} > umbral {umbral_mae_frame}); con solo 2 frames "
                    f"no se puede determinar cuál es el anómalo."
                )

    for (n1, n2), (m, h) in mae_matrix.items():
        if h < umbral_hist:
            problemas.append(
                f"frame{n1} y frame{n2} tienen histogramas de color muy distintos "
                f"(correlación={h:.2f} < umbral {umbral_hist}), sugiere contenido distinto."
            )

    # --- Ground truth frente al promedio de los cuadros con jitter ---
    promedio_frames = np.mean(list(arrays.values()), axis=0)

    if grupo.gt is not None:
        try:
            gt_arr = cargar_como_array(grupo.gt, resize_a=FRAME_RES)
            m = mae_gris(gt_arr, promedio_frames)
            h = hist_correlacion(gt_arr, promedio_frames)
            metricas["gt_mae"] = m
            metricas["gt_hist"] = h
            if m > umbral_mae_gt:
                problemas.append(
                    f"El ground truth difiere fuertemente del promedio de los frames "
                    f"(MAE={m:.1f} > umbral {umbral_mae_gt}). Posible mismatch de "
                    f"escena/posición entre GT y frames."
                )
            if h < umbral_hist:
                problemas.append(
                    f"El ground truth y los frames tienen histogramas de color muy "
                    f"distintos (correlación={h:.2f} < umbral {umbral_hist})."
                )
        except Exception as e:
            problemas.append(f"No se pudo cargar el GT para análisis visual ({e}).")

    # --- Captura con TAA frente al promedio de los cuadros con jitter ---
    # Se usa el mismo umbral que para el ground truth.
    if grupo.taa is not None:
        try:
            taa_arr = cargar_como_array(grupo.taa)
            m = mae_gris(taa_arr, promedio_frames)
            h = hist_correlacion(taa_arr, promedio_frames)
            metricas["taa_mae"] = m
            metricas["taa_hist"] = h
            if m > umbral_mae_gt:
                problemas.append(
                    f"El cuadro TAA540p difiere fuertemente del promedio de los frames "
                    f"(MAE={m:.1f} > umbral {umbral_mae_gt}). Posible mismatch de "
                    f"escena/posición entre TAA y frames."
                )
            if h < umbral_hist:
                problemas.append(
                    f"El cuadro TAA540p y los frames tienen histogramas de color muy "
                    f"distintos (correlación={h:.2f} < umbral {umbral_hist})."
                )
        except Exception as e:
            problemas.append(f"No se pudo cargar el TAA540p para análisis visual ({e}).")

    return problemas, metricas


# ---------------------------------------------------------------------------
# Escena, posición y cúpula de cada grupo, para agregar las métricas
# ---------------------------------------------------------------------------

# Extrae escena y posición del nombre base:
#   train_escena01_posicion01 -> escena "01", posición "01"
#   eval_escena1_posicion_1   -> escena "1",  posición "1"
BASE_RE = re.compile(
    r"^(?:train|eval)_escena(?P<escena>\d+)_posicion_?(?P<posicion>\d+)$"
)


def extraer_escena_posicion(base: str):
    """Devuelve (escena, posición) como texto, o (None, None) si el nombre no coincide."""
    m = BASE_RE.match(base)
    if not m:
        return None, None
    return m.group("escena"), m.group("posicion")


def extraer_cupula(carpeta: Path) -> str:
    """La cúpula es el nombre de la carpeta que contiene las imágenes, por ejemplo "Cupula1"."""
    return carpeta.name


def fmt(v):
    """Da formato de tres decimales a un valor para el CSV, o texto vacío si no existe."""
    return "" if v is None else f"{v:.3f}"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Valida completitud, formato/resolución y anomalías visuales "
                    "del dataset de captura Godot."
    )
    parser.add_argument("root", type=str, help="Carpeta raíz del dataset.")
    parser.add_argument(
        "--reporte", type=str, default="reporte_problemas.csv",
        help="Ruta de un .csv donde volcar todos los problemas encontrados. "
             "Default: reporte_problemas.csv (se genera aunque esté vacío)."
    )
    parser.add_argument(
        "--metricas", type=str, default="reporte_metricas_por_grupo.csv",
        help="Ruta de un .csv con las métricas numéricas de CADA grupo (haya o no "
             "anomalía), para respaldar cuantitativamente la validación. "
             "Default: reporte_metricas_por_grupo.csv."
    )
    parser.add_argument(
        "--resumen", type=str, default="reporte_resumen_escena_cupula.csv",
        help="Ruta de un .csv con estadísticos agregados (promedio, máximo, mínimo, "
             "desviación estándar) de las métricas, agrupados por escena y por "
             "cúpula. Default: reporte_resumen_escena_cupula.csv."
    )
    parser.add_argument(
        "--mae-frame", type=float, default=20.0,
        help="Umbral de MAE (0-255) para marcar un frame como anómalo respecto a los "
             "demás frames del mismo grupo. Default: 20."
    )
    parser.add_argument(
        "--mae-gt", type=float, default=35.0,
        help="Umbral de MAE (0-255) para marcar el GT o el TAA540p como muy distinto "
             "del promedio de los frames del grupo. Default: 35 (el GT en 4K "
             "reescalado y sin TAA es esperablemente más distinto que un frame vs otro)."
    )
    parser.add_argument(
        "--hist-corr", type=float, default=0.90,
        help="Umbral mínimo de correlación de histograma de color (0-1) por debajo del "
             "cual se marca como anomalía de contenido. Default: 0.90."
    )
    parser.add_argument(
        "--sin-anomalias", action="store_true",
        help="Omite el análisis de anomalías visuales (solo valida completitud/formato). "
             "Útil para una ejecución rápida en datasets grandes."
    )
    args = parser.parse_args()

    root = Path(args.root)
    if not root.exists() or not root.is_dir():
        print(f"Error: '{root}' no existe o no es una carpeta.", file=sys.stderr)
        sys.exit(1)

    # La captura con TAA solo es obligatoria en el conjunto de evaluación.
    exigir_taa_en = {"Evaluacion"}

    print(f"Escaneando: {root.resolve()}")
    grupos = recolectar_grupos(root)
    print(f"Grupos (escena+posición+cúpula) encontrados: {len(grupos)}")
    print()

    reporte_filas = []
    metricas_filas = []
    grupos_con_problemas = 0
    total_problemas = 0
    grupos_sin_escena_detectada = 0

    METRIC_KEYS = ["frame_mae_max", "frame_mae_prom", "frame_hist_min",
                   "gt_mae", "gt_hist", "taa_mae", "taa_hist"]

    # Recorre los grupos en orden de conjunto, carpeta y nombre base, para que
    # la salida y los CSV tengan un orden estable entre ejecuciones.
    for clave in sorted(grupos.keys(), key=lambda k: (str(k[0]), str(k[1]), str(k[2]))):
        grupo = grupos[clave]
        problemas = []
        problemas += validar_completitud_formato(grupo, exigir_taa_en)

        metricas = {k: None for k in METRIC_KEYS}
        if not args.sin_anomalias:
            problemas_anom, metricas = validar_anomalias(
                grupo, args.mae_frame, args.mae_gt, args.hist_corr
            )
            problemas += problemas_anom

        escena, posicion = extraer_escena_posicion(grupo.base)
        cupula = extraer_cupula(grupo.carpeta)
        if escena is None:
            grupos_sin_escena_detectada += 1

        fila = {
            "dataset": grupo.dataset,
            "escena": escena if escena is not None else "",
            "posicion": posicion if posicion is not None else "",
            "cupula": cupula,
            "carpeta": str(grupo.carpeta),
            "base": grupo.base,
            "n_problemas": len(problemas),
        }
        fila.update({k: fmt(metricas.get(k)) for k in METRIC_KEYS})
        metricas_filas.append(fila)

        if problemas:
            grupos_con_problemas += 1
            total_problemas += len(problemas)
            print(f"[{grupo.dataset}] {grupo.carpeta} :: {grupo.base}")
            for p in problemas:
                print(f"   - {p}")
                reporte_filas.append({
                    "dataset": grupo.dataset,
                    "carpeta": str(grupo.carpeta),
                    "base": grupo.base,
                    "problema": p,
                })
            print()

    print("=" * 70)
    print(f"Grupos totales:        {len(grupos)}")
    print(f"Grupos con problemas:  {grupos_con_problemas}")
    print(f"Problemas totales:     {total_problemas}")
    if grupos_sin_escena_detectada:
        print(f"AVISO: {grupos_sin_escena_detectada} grupo(s) con nombre que no matchea "
              f"el patrón escena/posición esperado; quedan en el CSV de métricas con "
              f"esos campos vacíos, revísalos manualmente.")

    # --- CSV de problemas: se escribe siempre, aunque no haya problemas ---
    with open(args.reporte, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["dataset", "carpeta", "base", "problema"])
        writer.writeheader()
        writer.writerows(reporte_filas)
    print(f"Reporte de problemas guardado en: {args.reporte}")

    # --- CSV con las métricas de cada grupo ---
    with open(args.metricas, "w", newline="", encoding="utf-8") as f:
        campos = ["dataset", "escena", "posicion", "cupula", "carpeta", "base",
                  "n_problemas"] + METRIC_KEYS
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        writer.writerows(metricas_filas)
    print(f"Métricas por grupo guardadas en: {args.metricas}")

    # --- CSV con estadísticos agregados por escena, por cúpula y por conjunto ---
    def agregado(valores):
        # Promedio, máximo, mínimo, desviación estándar poblacional y número de
        # valores disponibles, ignorando los grupos sin dato para esa métrica.
        vals = np.array([v for v in valores if v is not None], dtype=np.float64)
        if vals.size == 0:
            return None, None, None, None, 0
        return (float(vals.mean()), float(vals.max()), float(vals.min()),
                float(vals.std()), int(vals.size))

    resumen_filas = []

    def agregar_resumen_por(nombre_dim, valor_dim, filas_grupo):
        # Agrega una fila por métrica para el subconjunto de grupos indicado.
        for metrica in METRIC_KEYS:
            valores = [
                float(f[metrica]) if f[metrica] != "" else None
                for f in filas_grupo
            ]
            prom, mx, mn, std, n = agregado(valores)
            resumen_filas.append({
                "dimension": nombre_dim,
                "valor": valor_dim,
                "metrica": metrica,
                "n_grupos_con_dato": n,
                "promedio": fmt(prom),
                "maximo": fmt(mx),
                "minimo": fmt(mn),
                "desv_std": fmt(std),
            })

    por_escena = defaultdict(list)
    por_cupula = defaultdict(list)
    por_dataset = defaultdict(list)
    for fila in metricas_filas:
        if fila["escena"] != "":
            por_escena[(fila["dataset"], fila["escena"])].append(fila)
        por_cupula[(fila["dataset"], fila["cupula"])].append(fila)
        por_dataset[fila["dataset"]].append(fila)

    for (dataset, escena), filas_grupo in sorted(por_escena.items()):
        agregar_resumen_por(f"escena ({dataset})", escena, filas_grupo)
    for (dataset, cupula), filas_grupo in sorted(por_cupula.items()):
        agregar_resumen_por(f"cupula ({dataset})", cupula, filas_grupo)
    for dataset, filas_grupo in sorted(por_dataset.items()):
        agregar_resumen_por("dataset", dataset, filas_grupo)

    with open(args.resumen, "w", newline="", encoding="utf-8") as f:
        campos = ["dimension", "valor", "metrica", "n_grupos_con_dato",
                  "promedio", "maximo", "minimo", "desv_std"]
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        writer.writerows(resumen_filas)
    print(f"Resumen agregado por escena/cúpula/dataset guardado en: {args.resumen}")

    if grupos_con_problemas == 0:
        print("No se encontraron problemas de completitud/formato/anomalías. "
              "Ver los CSV de métricas y resumen para el respaldo cuantitativo.")


if __name__ == "__main__":
    main()