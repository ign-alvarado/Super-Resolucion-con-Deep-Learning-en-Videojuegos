"""
Comparador interactivo de N imágenes (LR/SR/TAA/GT o cualquier combinación) con
selector de región y cálculo de métricas (PSNR, SSIM, MAE) contra un ground truth.

Inspirado en el flujo de NVIDIA ICAT: se cargan N imágenes como "tracks", y se
puede decidir cuántas y cuáles se muestran en pantalla en un momento dado sin
afectar el cálculo de métricas, que siempre usa TODOS los tracks cargados.

USO:
    python comparador_regiones.py                     modo interactivo
    python comparador_regiones.py mi_proyecto.json    modo interactivo con un proyecto guardado
    python comparador_regiones.py --batch             modo por lotes (ver al final del archivo)

El programa abre la ventana directamente, sin preguntas por consola. Si no se
pasa un proyecto .json como argumento, arranca sin imágenes cargadas (con un
mensaje en pantalla) hasta que uses los botones de la barra superior:
    - "Cargar imagenes"    (tecla 'n'): reemplaza el set actual por uno nuevo
    - "Abrir proyecto"     (tecla 'o'): carga un .json guardado previamente
    - "Guardar proyecto"   (tecla 's'): guarda el set actual como .json

El ground truth se detecta automáticamente por tener "_gt_" o "_gt." en el nombre.

CONTROLES:
    - Mover el mouse:             el cuadrado rojo sigue al cursor en tiempo real
    - Rueda del mouse:            zoom in / zoom out (todos los paneles visibles),
                                   centrado en el cursor, manteniendo siempre la
                                   proporción real de la imagen (nunca deforma ni
                                   oculta contenido)
    - Ctrl + rueda del mouse:     agranda/achica el cuadrado rojo (mínimo 100x100 px)
    - Click derecho (mantener):   arrastrar para desplazarse (pan)
    - Flechas del teclado:        desplaza el cuadrado rojo con control fino
    - Click izquierdo:            captura el recorte de CADA track cargado (estén
                                   visibles o no) en la posición actual, calcula
                                   métricas contra el GT, y guarda en capturas/NN/
    - Teclas '1'-'9':              muestra/oculta el track correspondiente (por
                                   orden de carga) sin afectar el cálculo de métricas
    - Tecla 'a':                   muestra todos los tracks
    - Tecla 'n':                   carga un nuevo set de imágenes (reemplaza el actual)
    - Tecla 'o':                   abre un proyecto .json existente
    - Tecla 's':                   guarda la sesión actual como proyecto .json
    - Tecla 'r':                   resetea el zoom a la vista completa Y el
                                   tamaño del cuadrado rojo a su valor inicial (100x100 px)
    - Tecla 'q' o ESC:             cierra el programa
    - La ventana es redimensionable con el mouse (arrastrando el borde); las
      imágenes nunca se deforman: si la proporción del panel no calza con la
      de la imagen, se agregan márgenes negros (letterbox) en vez de estirar.

MÉTRICAS EN VIVO: si hay un ground truth detectado, debajo de cada imagen se
muestra PSNR/SSIM/MAE contra el GT en tiempo casi real (~12 actualizaciones
por segundo), calculadas en paralelo (un hilo por track, aprovechando los
núcleos disponibles del equipo) sin bloquear el resto del programa. Estas
métricas en vivo son solo para guiar visualmente dónde capturar: NO se
guardan en ningún archivo. Al hacer click izquierdo sí se recalculan y se
guardan en capturas/NN/ (ver más abajo).

MODO POR LOTES: recalcula las métricas de las nueve regiones de interés
para todas las variantes, a partir de las coordenadas guardadas en
metricas_1.txt a metricas_9.txt, sin abrir la ventana. Ver la sección
"MODO BATCH" al final del archivo.

DEPENDENCIAS (instalar una sola vez):
    pip install opencv-python pillow numpy torch torchmetrics
    pip install openpyxl   (opcional, para exportar métricas también a .xlsx)
"""

import os
import re
import sys
import json
import csv
import time
import threading
import glob
import numpy as np
import cv2
from PIL import Image

import torch
from torchmetrics.image import PeakSignalNoiseRatio, StructuralSimilarityIndexMeasure
from torchmetrics import MeanAbsoluteError
from concurrent.futures import ThreadPoolExecutor

# ==========================================================================
# CONFIGURACIÓN
# ==========================================================================

CARPETA_RAIZ = os.getcwd()
CARPETA_CAPTURAS = os.path.join(CARPETA_RAIZ, "capturas")

TAMANO_INICIAL_CUADRO = 100
TAMANO_MINIMO_CUADRO = 100
PASO_ZOOM_CUADRO = 10
PASO_FLECHA = 5
FACTOR_ZOOM_IMAGEN = 0.9
ZOOM_W_MINIMO = 30  # ancho mínimo del recorte, en píxeles de imagen

ANCHO_VENTANA_INICIAL = 1600
ALTO_VENTANA_INICIAL = 720
ALTO_FRANJA_TEXTO = 70
ALTO_BARRA_BOTONES = 44
ALTO_PIE_METRICAS = 26  # franja de métricas en vivo debajo de cada panel de imagen

DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

WINDOW_NAME = "Comparador de regiones - TT2"

# ==========================================================================
# DIÁLOGOS NATIVOS (tkinter)
# ==========================================================================


def seleccionar_archivos_dialogo():
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    rutas = filedialog.askopenfilenames(
        title="Selecciona las imágenes a comparar (1 o más)",
        filetypes=[("Imágenes PNG", "*.png"), ("Todas", "*.*")],
    )
    root.destroy()
    return list(rutas)


def abrir_proyecto_dialogo():
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    ruta = filedialog.askopenfilename(
        title="Selecciona un proyecto .json", filetypes=[("Proyecto JSON", "*.json")]
    )
    root.destroy()
    return ruta


def guardar_proyecto_dialogo():
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    ruta_salida = filedialog.asksaveasfilename(
        title="Guardar proyecto como...", defaultextension=".json",
        filetypes=[("Proyecto JSON", "*.json")],
    )
    root.destroy()
    return ruta_salida


def cargar_proyecto_por_argumento():
    """Si el programa se lanzó con `python comparador_regiones.py proyecto.json`,
    se precarga ese proyecto. Si no, se retorna None y el programa arranca con
    la ventana vacía, mostrando el placeholder hasta que el usuario use los
    botones en pantalla."""
    if len(sys.argv) > 1 and sys.argv[1].lower().endswith(".json"):
        ruta_json = sys.argv[1]
        with open(ruta_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        rutas = data["imagenes"]
        faltantes = [r for r in rutas if not os.path.exists(r)]
        if faltantes:
            print(f"[Error] El proyecto referencia archivos que no existen: {faltantes}")
            return None
        print(f"Proyecto cargado desde {ruta_json} ({len(rutas)} imágenes).")
        return rutas
    return None


def detectar_indice_gt(nombres):
    candidatos = [i for i, n in enumerate(nombres) if re.search(r"_gt[._]", n)]
    if len(candidatos) == 0:
        print("[Aviso] No se detectó ningún archivo con '_gt_' en el nombre.")
        print("        El comparador funcionará sin cálculo de métricas.")
        return None
    if len(candidatos) > 1:
        print(f"[Aviso] Se detectó más de un posible GT ({[nombres[i] for i in candidatos]}).")
        print(f"        Se usará el primero encontrado: {nombres[candidatos[0]]}")
    return candidatos[0]


def guardar_proyecto(rutas):
    ruta_salida = guardar_proyecto_dialogo()
    if not ruta_salida:
        print("[Cancelado] No se guardó el proyecto.")
        mostrar_aviso(["Guardado cancelado"])
        return
    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump({"imagenes": rutas}, f, indent=2, ensure_ascii=False)
    print(f"[OK] Proyecto guardado en: {ruta_salida}")
    mostrar_aviso([f"Proyecto guardado: {os.path.basename(ruta_salida)}"])


# ==========================================================================
# ESTADO GLOBAL DE IMÁGENES ("tracks") — mutable en tiempo de ejecución
# ==========================================================================

datos = {
    "rutas_imagenes": [],
    "nombres_archivos": [],
    "imagenes_rgb": [],
    "imagenes_bgr": [],
    "n_tracks": 0,
    "idx_gt": None,
    "visibles": [],
    "W": 0,
    "H": 0,
}


def cargar_set_de_imagenes(rutas, reset_vista=True):
    """Carga (o reemplaza por completo) el set de imágenes activo. Las
    imágenes previamente cargadas se descartan, tal como si el programa se
    hubiese reiniciado con un set distinto."""
    nombres = [os.path.basename(r) for r in rutas]
    imagenes_rgb = [np.array(Image.open(r).convert("RGB")) for r in rutas]
    imagenes_bgr = [cv2.cvtColor(im, cv2.COLOR_RGB2BGR) for im in imagenes_rgb]

    n_tracks = len(imagenes_rgb)
    idx_gt = detectar_indice_gt(nombres)

    alturas = [im.shape[0] for im in imagenes_rgb]
    anchos = [im.shape[1] for im in imagenes_rgb]
    if len(set(alturas)) > 1 or len(set(anchos)) > 1:
        print("[Aviso] Las imágenes no tienen todas el mismo tamaño:")
        for n, im in zip(nombres, imagenes_rgb):
            print(f"   {n}: {im.shape[1]}x{im.shape[0]}")
        print("El recorte usará las mismas coordenadas en todas; verificar alineación.")

    datos["rutas_imagenes"] = list(rutas)
    datos["nombres_archivos"] = nombres
    datos["imagenes_rgb"] = imagenes_rgb
    datos["imagenes_bgr"] = imagenes_bgr
    datos["n_tracks"] = n_tracks
    datos["idx_gt"] = idx_gt
    datos["visibles"] = [True] * n_tracks
    datos["W"] = imagenes_rgb[0].shape[1]
    datos["H"] = imagenes_rgb[0].shape[0]

    if reset_vista:
        estado["cx"], estado["cy"] = datos["W"] / 2, datos["H"] / 2
        estado["tam"] = float(TAMANO_INICIAL_CUADRO)
        estado["vx0"] = 0.0
        estado["vy_centro"] = datos["H"] / 2
        estado["zoom_w"] = float(datos["W"])

    print(f"Tracks cargados: {n_tracks}. Usa las teclas 1-{min(9, n_tracks)} para mostrar/ocultar cada uno.")


def accion_cargar_imagenes_nuevas():
    rutas = seleccionar_archivos_dialogo()
    if len(rutas) < 1:
        print("[Cancelado] No se seleccionó ninguna imagen nueva.")
        mostrar_aviso(["Carga cancelada"])
        return
    cargar_set_de_imagenes(rutas, reset_vista=True)
    mostrar_aviso([f"{len(rutas)} imagen(es) cargada(s) con éxito"])


def accion_abrir_proyecto():
    ruta_json = abrir_proyecto_dialogo()
    if not ruta_json:
        print("[Cancelado] No se seleccionó proyecto.")
        mostrar_aviso(["Apertura cancelada"])
        return
    with open(ruta_json, "r", encoding="utf-8") as f:
        data = json.load(f)
    rutas = data["imagenes"]
    faltantes = [r for r in rutas if not os.path.exists(r)]
    if faltantes:
        print(f"[Error] El proyecto referencia archivos que no existen: {faltantes}")
        mostrar_aviso(["Error: faltan archivos del proyecto"])
        return
    cargar_set_de_imagenes(rutas, reset_vista=True)
    mostrar_aviso([f"Proyecto cargado: {os.path.basename(ruta_json)}"])


def accion_guardar_proyecto():
    guardar_proyecto(datos["rutas_imagenes"])


# ==========================================================================
# MÉTRICAS
# ==========================================================================
#
# psnr_metric/ssim_metric/mae_metric son módulos de PyTorch CON ESTADO
# interno (acumulan sumas/contadores en cada llamada). Si varios hilos
# llamaran a la MISMA instancia en paralelo, ese estado compartido se
# corrompería entre hilos (condición de carrera), dando resultados
# incorrectos — no solo un problema de rendimiento, sino de exactitud. Para
# paralelizar de forma segura sin tocar el resultado numérico, cada hilo usa
# su PROPIA instancia (vía threading.local), creada una sola vez por hilo la
# primera vez que la necesita.
_metricas_por_hilo = threading.local()


def _obtener_metricas_del_hilo():
    if not hasattr(_metricas_por_hilo, "psnr"):
        _metricas_por_hilo.psnr = PeakSignalNoiseRatio(data_range=1.0).to(DEVICE)
        _metricas_por_hilo.ssim = StructuralSimilarityIndexMeasure(data_range=1.0).to(DEVICE)
        _metricas_por_hilo.mae = MeanAbsoluteError().to(DEVICE)
    return _metricas_por_hilo.psnr, _metricas_por_hilo.ssim, _metricas_por_hilo.mae


def calcular_metricas(pred_rgb, target_rgb):
    # Calcula PSNR, SSIM y MAE de un recorte contra el recorte del GT, con
    # valores normalizados a [0, 1] (data_range = 1,0), igual que en los
    # notebooks de evaluación.
    # Los recortes vienen de un slicing (im_rgb[y0:y1, x0:x1]) y no son
    # contiguos en memoria; torchmetrics requiere tensores contiguos, así que
    # se copian con .copy() y se reordenan con .contiguous() tras permute().
    psnr_metric, ssim_metric, mae_metric = _obtener_metricas_del_hilo()
    pred = torch.from_numpy(pred_rgb.copy()).permute(2, 0, 1).contiguous().float().unsqueeze(0).to(DEVICE) / 255.0
    target = torch.from_numpy(target_rgb.copy()).permute(2, 0, 1).contiguous().float().unsqueeze(0).to(DEVICE) / 255.0
    with torch.no_grad():
        return {
            "psnr": psnr_metric(pred, target).item(),
            "ssim": ssim_metric(pred, target).item(),
            "mae": mae_metric(pred, target).item(),
        }


# --------------------------------------------------------------------------
# EJECUTOR EN PARALELO (para métricas en vivo, un track por hilo)
# --------------------------------------------------------------------------
# El número de hilos se detecta dinámicamente según el hardware disponible en
# cada máquina (os.cpu_count()), en vez de un número fijo, para aprovechar
# tantos núcleos como existan sin sobre-suscribir en equipos con pocos.
# threading (no multiprocessing) porque los tensores/arrays se comparten en
# memoria sin necesidad de serializar entre procesos, y porque numpy/PyTorch
# liberan el GIL durante sus operaciones pesadas (slicing, convoluciones,
# reducciones), permitiendo paralelismo real en CPU para este tipo de carga.
N_HILOS = max(1, os.cpu_count() or 1)
executor_metricas = ThreadPoolExecutor(max_workers=N_HILOS)


# --------------------------------------------------------------------------
# MÉTRICAS EN VIVO (throttled a 12 Hz, calculadas EN PARALELO): se recalculan
# mientras el cuadro rojo se mueve, mostrando PSNR/SSIM/MAE de cada track
# contra el GT en tiempo casi real, sin volver a escribir archivos (eso solo
# ocurre en capturar(), con click izquierdo). 12 Hz (~83ms entre
# actualizaciones) es un buen balance: perceptualmente se siente "en vivo"
# (por encima del umbral de ~8-10 Hz donde un valor que cambia deja de
# sentirse entrecortado), sin recalcular en cada MOUSEMOVE (que dispara
# decenas de veces por segundo).
#
# Cada track se calcula en un hilo separado del pool (executor_metricas), y
# además el lanzamiento de esos hilos es NO BLOQUEANTE: actualizar_metricas_
# vivo() dispara los futuros y retorna de inmediato sin esperar el resultado,
# así el hilo principal (render + eventos de mouse) nunca se detiene mientras
# se calcula. El resultado se recoge en una llamada posterior, cuando ya esté
# listo — si aún no lo está, simplemente se sigue mostrando el último valor
# disponible en pantalla.
INTERVALO_METRICAS_VIVO = 1.0 / 12.0

estado_metricas_vivo = {
    "ultimo_calculo": 0.0,
    "ultimo_cx": None,
    "ultimo_cy": None,
    "ultimo_tam": None,
    "resultados": {},  # {indice_track: {"psnr":.., "ssim":.., "mae":..}}
    "futuros_en_curso": {},  # {indice_track: Future} mientras se calculan
}


def actualizar_metricas_vivo():
    """No bloqueante. Si corresponde (throttling + cuadro realmente movido),
    lanza un cálculo por track EN PARALELO (un hilo cada uno, hasta N_HILOS a
    la vez) y retorna inmediatamente sin esperar los resultados. Además,
    recoge los resultados de cálculos lanzados en llamadas anteriores que ya
    hayan terminado."""
    if datos["idx_gt"] is None or datos["n_tracks"] == 0:
        return

    # recoger resultados de futuros ya lanzados que hayan terminado
    futuros = estado_metricas_vivo["futuros_en_curso"]
    for idx in list(futuros.keys()):
        fut = futuros[idx]
        if fut.done():
            try:
                estado_metricas_vivo["resultados"][idx] = fut.result()
            except Exception as e:
                print(f"[Aviso] Error calculando métricas en vivo para track {idx}: {e}")
            del futuros[idx]

    ahora = time.time()
    if ahora - estado_metricas_vivo["ultimo_calculo"] < INTERVALO_METRICAS_VIVO:
        return

    cx, cy, tam = estado["cx"], estado["cy"], estado["tam"]
    if (cx == estado_metricas_vivo["ultimo_cx"] and cy == estado_metricas_vivo["ultimo_cy"]
            and tam == estado_metricas_vivo["ultimo_tam"]):
        return

    # si aún hay cálculos pendientes de la ronda anterior, se espera a que
    # terminen antes de lanzar una nueva ronda (evita amontonar trabajo si el
    # hardware es más lento que el intervalo de refresco de 12 Hz)
    if futuros:
        return

    W, H = datos["W"], datos["H"]
    tam_i = int(tam)
    x0 = int(np.clip(round(cx - tam_i / 2), 0, W - tam_i))
    y0 = int(np.clip(round(cy - tam_i / 2), 0, H - tam_i))
    x1, y1 = x0 + tam_i, y0 + tam_i

    imagenes_rgb = datos["imagenes_rgb"]
    idx_gt = datos["idx_gt"]
    gt_recorte = imagenes_rgb[idx_gt][y0:y1, x0:x1]

    for i, im_rgb in enumerate(imagenes_rgb):
        if i == idx_gt:
            continue
        recorte = im_rgb[y0:y1, x0:x1]
        futuros[i] = executor_metricas.submit(calcular_metricas, recorte, gt_recorte)

    estado_metricas_vivo["ultimo_calculo"] = ahora
    estado_metricas_vivo["ultimo_cx"] = cx
    estado_metricas_vivo["ultimo_cy"] = cy
    estado_metricas_vivo["ultimo_tam"] = tam


def siguiente_carpeta_captura():
    os.makedirs(CARPETA_CAPTURAS, exist_ok=True)
    existentes = [
        d for d in os.listdir(CARPETA_CAPTURAS)
        if os.path.isdir(os.path.join(CARPETA_CAPTURAS, d)) and re.fullmatch(r"\d+", d)
    ]
    numeros = sorted(int(d) for d in existentes)
    siguiente = 1 if not numeros else numeros[-1] + 1
    ruta = os.path.join(CARPETA_CAPTURAS, f"{siguiente:02d}")
    os.makedirs(ruta, exist_ok=False)
    return ruta


# ==========================================================================
# ESTADO DE VISTA / CUADRO / PAN
# ==========================================================================
#
# MODELO DE ZOOM ESTILO "PILARES" (como NVIDIA ICAT):
#   - (vx0, zoom_w) definen el recorte HORIZONTAL de la imagen que se ve.
#     Ese recorte SIEMPRE se escala para llenar exactamente el ancho del
#     panel: no hay estado independiente para el alto visible.
#   - El alto visible se DERIVA cada frame de esa escala horizontal, en
#     calcular_geometria_pilar: se muestran tantos píxeles verticales de la
#     imagen como quepan en el panel a esa escala. Si sobra espacio vertical
#     (la imagen completa en alto ya cabe), se rellena con letterbox negro,
#     centrado. Si no alcanza a caber toda la imagen, el sobrante se recorta
#     arriba/abajo (sin negro), centrado en torno a estado["vy_centro"].
#   - Como el alto no es un estado independiente, no puede desincronizarse del
#     ancho: la geometría se recalcula en cada frame a partir de un único
#     número (zoom_w), y esa misma geometría la usan tanto el dibujo como la
#     conversión de las coordenadas del mouse.

estado = {
    "cx": 0.0, "cy": 0.0,
    "tam": float(TAMANO_INICIAL_CUADRO),
    "vx0": 0.0,
    "vy_centro": 0.0,  # centro vertical de la VISTA (independiente del cuadro rojo)
    "zoom_w": 100.0,
    "panning": False,
    "pan_start_mouse": None,
    "pan_start_view": None,
    # geometría del pilar del frame más reciente (ver calcular_geometria_pilar),
    # y el recorte horizontal usado para ese frame; las usan los eventos de
    # mouse para convertir coordenadas de pantalla a coordenadas de imagen.
    "panel_w": 400, "panel_h": 300,
    "recorte_x0": 0, "recorte_x1": 400,
    "geo": None,
    # mensaje temporal en pantalla (aviso de captura exitosa + métricas resumidas)
    "aviso_texto": [],
    "aviso_hasta": 0.0,
    # rectángulos de hit-testing de los botones (recalculados cada frame)
    "botones_rects": [],  # lista de (x0, y0, x1, y1, callback)
}

DURACION_AVISO_SEGUNDOS = 4.0


def mostrar_aviso(lineas):
    """Programa un aviso en pantalla (lista de líneas) visible por unos segundos."""
    estado["aviso_texto"] = list(lineas)
    estado["aviso_hasta"] = time.time() + DURACION_AVISO_SEGUNDOS


def clamp_vista():
    W, H = datos["W"], datos["H"]
    estado["zoom_w"] = float(np.clip(estado["zoom_w"], ZOOM_W_MINIMO, W))
    estado["vx0"] = float(np.clip(estado["vx0"], 0, max(0, W - estado["zoom_w"])))
    estado["vy_centro"] = float(np.clip(estado["vy_centro"], 0, H))


def clamp_centro_cuadro():
    W, H = datos["W"], datos["H"]
    mitad = estado["tam"] / 2
    estado["cx"] = float(np.clip(estado["cx"], mitad, W - mitad))
    estado["cy"] = float(np.clip(estado["cy"], mitad, H - mitad))


def dibujar_texto_con_fondo(img, texto, org, escala=0.5, color=(255, 255, 255), grosor=1):
    (tw, th), baseline = cv2.getTextSize(texto, cv2.FONT_HERSHEY_SIMPLEX, escala, grosor)
    x, y = org
    x0, y0 = max(0, x - 3), max(0, y - th - 5)
    x1, y1 = min(img.shape[1], x + tw + 3), min(img.shape[0], y + baseline + 3)
    if x1 <= x0 or y1 <= y0:
        return
    sub = img[y0:y1, x0:x1]
    fondo = np.zeros_like(sub)
    cv2.addWeighted(sub, 0.35, fondo, 0.65, 0, dst=sub)
    cv2.putText(img, texto, (x, y), cv2.FONT_HERSHEY_SIMPLEX, escala, color, grosor, cv2.LINE_AA)


# ==========================================================================
# BARRA DE BOTONES (dibujada en pantalla, con hit-testing propio de mouse)
# ==========================================================================

DEFINICION_BOTONES = [
    ("Cargar imagenes", accion_cargar_imagenes_nuevas),
    ("Abrir proyecto", accion_abrir_proyecto),
    ("Guardar proyecto", accion_guardar_proyecto),
]


def dibujar_barra_botones(ancho_total):
    barra = np.full((ALTO_BARRA_BOTONES, max(1, ancho_total), 3), (40, 40, 40), dtype=np.uint8)
    rects = []
    x_cursor = 10
    pad_x = 14
    for etiqueta, callback in DEFINICION_BOTONES:
        (tw, th), baseline = cv2.getTextSize(etiqueta, cv2.FONT_HERSHEY_SIMPLEX, 0.52, 1)
        ancho_boton = tw + pad_x * 2
        alto_boton = ALTO_BARRA_BOTONES - 12
        y0 = 6
        y1 = y0 + alto_boton
        x0 = x_cursor
        x1 = x0 + ancho_boton

        cv2.rectangle(barra, (x0, y0), (x1, y1), (75, 75, 75), -1)
        cv2.rectangle(barra, (x0, y0), (x1, y1), (120, 120, 120), 1)
        texto_x = x0 + pad_x
        texto_y = y0 + alto_boton // 2 + th // 2
        cv2.putText(barra, etiqueta, (texto_x, texto_y), cv2.FONT_HERSHEY_SIMPLEX,
                    0.52, (230, 230, 230), 1, cv2.LINE_AA)

        rects.append((x0, y0, x1, y1, callback))
        x_cursor = x1 + 10

    estado["botones_rects"] = rects
    return barra


def click_en_boton(x, y):
    """x,y en coordenadas de la barra de botones. Retorna True si el click
    fue consumido por un botón."""
    for (x0, y0, x1, y1, callback) in estado["botones_rects"]:
        if x0 <= x <= x1 and y0 <= y <= y1:
            callback()
            return True
    return False


# ==========================================================================
# LETTERBOX / RECORTE ESTILO "PILARES" (como NVIDIA ICAT)
# ==========================================================================
#
# MODELO:
#   - Cada panel ("pilar") tiene un ancho fijo (ancho_panel) y un alto fijo
#     (alto_panel), determinados por el número de tracks visibles y el
#     tamaño de la ventana.
#   - La imagen SIEMPRE se ajusta EXACTAMENTE al ancho del pilar (fit-width):
#     el recorte horizontal de la imagen [vx0, vx0+zoom_w] se escala para
#     ocupar el ancho completo del pilar, sin excepción y sin letterbox
#     lateral (salvo que zoom_w ya sea la imagen completa Y el aspecto de la
#     imagen sea más "alto" que el panel, caso borde de zoom-out extremo).
#   - Verticalmente, a esa misma escala horizontal, se muestran tantos
#     píxeles de la imagen como quepan en el alto del pilar. Si la imagen (a
#     esa escala) es más alta que el pilar, el sobrante se RECORTA arriba y
#     abajo (no se ve, y no hay franja negra ahí). Si es más baja que el
#     pilar, el sobrante sí se rellena con negro (letterbox vertical).
#   - El "zoom" con la rueda del mouse cambia zoom_w (cuánto ancho de imagen
#     entra en el pilar). El alto visible se DERIVA de esa escala, no se
#     guarda de forma independiente: por eso nunca puede haber un desfase
#     entre lo que se ve y cuánto "cabe" verticalmente.


def calcular_geometria_pilar(vx0, zoom_w, W, H, ancho_panel, alto_panel, vy_centro):
    """Devuelve la geometría completa de un pilar dado el recorte horizontal
    actual (vx0, zoom_w) y el centro vertical de la VISTA (vy_centro, no
    confundir con la posición del cuadro rojo). Retorna un diccionario con:
      - escala: píxeles de pantalla por píxel de imagen (siempre ancho_panel/zoom_w)
      - vy0_recorte, alto_recorte: qué franja vertical de la imagen se ve
      - off_y, dib_h: si alto_recorte*escala < alto_panel, hay letterbox
        vertical y el contenido se centra verticalmente con ese padding.
    """
    escala = ancho_panel / max(1e-6, zoom_w)

    # cuántos píxeles de imagen (verticalmente) caben en el alto del panel a esta escala
    alto_visible_img = alto_panel / escala

    if alto_visible_img >= H:
        # la imagen completa (en alto) cabe holgadamente: hay letterbox vertical
        alto_recorte = H
        vy0_recorte = 0.0
        dib_h = int(round(H * escala))
        off_y = (alto_panel - dib_h) // 2
    else:
        # la imagen es más alta que lo que cabe: se recorta arriba/abajo,
        # centrado en torno al CENTRO DE LA VISTA (vy_centro), que es
        # independiente de la posición del cuadro rojo (cy). Si se usara cy
        # aquí, mover el mouse para posicionar el cuadro rojo desplazaría
        # también la vista, dando la sensación de que la imagen "persigue"
        # al cursor y haciendo imposible apuntar con precisión.
        vy0_recorte = float(np.clip(vy_centro - alto_visible_img / 2, 0, max(0, H - alto_visible_img)))
        alto_recorte = alto_visible_img
        dib_h = alto_panel
        off_y = 0

    return {
        "escala": escala,
        "vy0_recorte": vy0_recorte,
        "alto_recorte": alto_recorte,
        "off_y": off_y,
        "dib_h": dib_h,
    }


def renderizar_panel(im_bgr, ancho_panel, alto_panel, x0, x1, geo):
    """Dibuja el pilar: recorta horizontalmente [x0:x1] y verticalmente según
    geo (vy0_recorte, alto_recorte), y lo escala a (ancho_panel, dib_h),
    centrado verticalmente con off_y si sobra espacio (letterbox)."""
    panel = np.zeros((alto_panel, ancho_panel, 3), dtype=np.uint8)
    y0r = int(round(geo["vy0_recorte"]))
    y1r = int(round(geo["vy0_recorte"] + geo["alto_recorte"]))
    y0r, y1r = max(0, y0r), min(im_bgr.shape[0], y1r)
    recorte = im_bgr[y0r:y1r, x0:x1]
    if recorte.shape[0] == 0 or recorte.shape[1] == 0:
        return panel
    dib_h = max(1, geo["dib_h"])
    redimensionado = cv2.resize(recorte, (ancho_panel, dib_h), interpolation=cv2.INTER_NEAREST)
    off_y = geo["off_y"]
    panel[off_y:off_y + dib_h, 0:ancho_panel] = redimensionado
    return panel




# ==========================================================================
# RENDERIZADO DE FRAME COMPLETO
# ==========================================================================


def renderizar_frame(ancho_ventana, alto_disponible):
    n_tracks = datos["n_tracks"]

    barra_botones = dibujar_barra_botones(ancho_ventana)

    if n_tracks == 0:
        # Sin imágenes cargadas todavía: se muestra un placeholder.
        placeholder = np.zeros((max(50, alto_disponible), max(1, ancho_ventana), 3), dtype=np.uint8)
        texto = "Sin imagenes cargadas -- usa 'Cargar imagenes' o 'Abrir proyecto' arriba"
        (tw, th), _ = cv2.getTextSize(texto, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
        tx = max(10, (ancho_ventana - tw) // 2)
        ty = max(30, placeholder.shape[0] // 2)
        cv2.putText(placeholder, texto, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX,
                    0.6, (170, 170, 170), 1, cv2.LINE_AA)
        estado["panel_w"] = ancho_ventana
        estado["panel_h"] = placeholder.shape[0]
        estado["geo"] = None

        franja = np.zeros((ALTO_FRANJA_TEXTO, max(1, ancho_ventana), 3), dtype=np.uint8)
        cv2.putText(franja, "Sin tracks cargados.", (10, 25), cv2.FONT_HERSHEY_SIMPLEX,
                    0.48, (255, 255, 255), 1, cv2.LINE_AA)
        salida = np.vstack([barra_botones, placeholder, franja])
        salida = aplicar_aviso(salida)
        return salida

    W, H = datos["W"], datos["H"]
    visibles = datos["visibles"]
    nombres_archivos = datos["nombres_archivos"]
    idx_gt = datos["idx_gt"]
    imagenes_bgr = datos["imagenes_bgr"]

    clamp_vista()
    clamp_centro_cuadro()

    indices_visibles = [i for i in range(n_tracks) if visibles[i]]
    if len(indices_visibles) == 0:
        indices_visibles = [0]  # nunca dejar la pantalla completamente vacía

    n_vis = len(indices_visibles)
    ancho_panel = max(50, ancho_ventana // n_vis)
    # se reserva ALTO_PIE_METRICAS para el pie de métricas en vivo debajo de
    # cada panel, solo si hay un GT detectado (si no, no hay nada que mostrar
    # ahí y se le da todo el espacio a la imagen).
    hay_pie_metricas = datos["idx_gt"] is not None
    alto_pie = ALTO_PIE_METRICAS if hay_pie_metricas else 0
    alto_panel = max(50, alto_disponible - alto_pie)

    if hay_pie_metricas:
        actualizar_metricas_vivo()

    x0 = int(round(estado["vx0"]))
    x1 = int(round(estado["vx0"] + estado["zoom_w"]))
    x0, x1 = max(0, x0), min(W, x1)
    if x1 <= x0:
        x1 = min(W, x0 + 1)

    # Geometría "pilar": SIEMPRE se calcula una sola vez aquí (misma fuente de
    # verdad para dibujar y para los eventos de mouse). El ancho SIEMPRE llena
    # el panel; el alto se deriva de esa escala y solo genera letterbox si,
    # incluso mostrando la imagen completa en alto, sobra espacio vertical.
    geo = calcular_geometria_pilar(estado["vx0"], estado["zoom_w"], W, H, ancho_panel, alto_panel, estado["vy_centro"])

    paneles = []
    for idx in indices_visibles:
        panel = renderizar_panel(imagenes_bgr[idx], ancho_panel, alto_panel, x0, x1, geo)

        escala_x = ancho_panel / max(1, (x1 - x0))
        escala_y = geo["dib_h"] / max(1e-6, geo["alto_recorte"])
        rx0 = int(round((estado["cx"] - estado["tam"] / 2 - x0) * escala_x))
        rx1 = int(round((estado["cx"] + estado["tam"] / 2 - x0) * escala_x))
        ry0 = geo["off_y"] + int(round((estado["cy"] - estado["tam"] / 2 - geo["vy0_recorte"]) * escala_y))
        ry1 = geo["off_y"] + int(round((estado["cy"] + estado["tam"] / 2 - geo["vy0_recorte"]) * escala_y))
        cv2.rectangle(panel, (rx0, ry0), (rx1, ry1), (0, 0, 255), 2)

        nombre = nombres_archivos[idx]
        etiqueta = f"[{idx+1}] {nombre}" + (" [GT]" if idx == idx_gt else "")
        dibujar_texto_con_fondo(panel, etiqueta, (8, 22), escala=0.5)

        if hay_pie_metricas:
            pie = np.zeros((ALTO_PIE_METRICAS, ancho_panel, 3), dtype=np.uint8)
            if idx == idx_gt:
                texto_pie = "Ground truth (referencia)"
                color_pie = (140, 140, 140)
            elif idx in estado_metricas_vivo["resultados"]:
                m = estado_metricas_vivo["resultados"][idx]
                texto_pie = f"PSNR {m['psnr']:.2f}dB | SSIM {m['ssim']:.3f} | MAE {m['mae']:.4f}"
                color_pie = (140, 255, 140)
            else:
                texto_pie = "calculando..."
                color_pie = (150, 150, 150)
            (tw, th), _ = cv2.getTextSize(texto_pie, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
            tx = max(4, (ancho_panel - tw) // 2)
            cv2.putText(pie, texto_pie, (tx, ALTO_PIE_METRICAS - 8), cv2.FONT_HERSHEY_SIMPLEX,
                        0.42, color_pie, 1, cv2.LINE_AA)
            panel = np.vstack([panel, pie])

        paneles.append(panel)

    fila = np.hstack(paneles)

    # se guarda la misma geometría usada para dibujar, para que los eventos
    # de mouse interpreten la pantalla de forma consistente con este frame.
    estado["panel_w"] = ancho_panel
    estado["panel_h"] = alto_panel
    estado["recorte_x0"], estado["recorte_x1"] = x0, x1
    estado["geo"] = geo

    franja = np.zeros((ALTO_FRANJA_TEXTO, fila.shape[1], 3), dtype=np.uint8)
    tracks_str = "".join(f"[{i+1}{'*' if visibles[i] else ' '}]" for i in range(n_tracks))
    texto1 = (f"Region:{int(estado['tam'])}px  centro:({estado['cx']:.0f},{estado['cy']:.0f})  "
              f"zoom_w:{estado['zoom_w']:.0f}  visibles:{n_vis}/{n_tracks} {tracks_str}")
    cv2.putText(franja, texto1, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 1, cv2.LINE_AA)
    texto2 = "click izq: capturar | der+arrastrar: pan | rueda: zoom | ctrl+rueda: tam.cuadro | 1-9: mostrar/ocultar track | a: todos | n: nuevas imagenes | o: abrir proyecto | s: guardar proyecto | r: reset | q: salir"
    cv2.putText(franja, texto2, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (190, 190, 190), 1, cv2.LINE_AA)

    barra_botones = dibujar_barra_botones(fila.shape[1])  # se redibuja al ancho real de la fila
    salida = np.vstack([barra_botones, fila, franja])
    salida = aplicar_aviso(salida)
    return salida


def aplicar_aviso(salida):
    """Superpone el aviso temporal (éxito de captura, error, etc.) arriba a
    la izquierda del frame ya compuesto, si hay uno activo."""
    if estado["aviso_texto"] and time.time() < estado["aviso_hasta"]:
        y_cursor = ALTO_BARRA_BOTONES + 30
        for linea in estado["aviso_texto"]:
            dibujar_texto_con_fondo(salida, linea, (12, y_cursor), escala=0.55,
                                     color=(120, 255, 120) if linea == estado["aviso_texto"][0] else (255, 255, 255))
            y_cursor += 26
    elif estado["aviso_texto"] and time.time() >= estado["aviso_hasta"]:
        estado["aviso_texto"] = []
    return salida


# ==========================================================================
# CAPTURA Y MÉTRICAS (siempre sobre TODOS los tracks cargados, visibles o no)
# ==========================================================================


def capturar():
    if datos["n_tracks"] == 0:
        mostrar_aviso(["No hay imagenes cargadas"])
        return

    W, H = datos["W"], datos["H"]
    imagenes_rgb = datos["imagenes_rgb"]
    nombres_archivos = datos["nombres_archivos"]
    idx_gt = datos["idx_gt"]

    tam = int(estado["tam"])
    x0 = int(np.clip(round(estado["cx"] - tam / 2), 0, W - tam))
    y0 = int(np.clip(round(estado["cy"] - tam / 2), 0, H - tam))
    x1, y1 = x0 + tam, y0 + tam

    carpeta_salida = siguiente_carpeta_captura()

    recortes_rgb = []
    for im_rgb, nombre in zip(imagenes_rgb, nombres_archivos):
        recorte = im_rgb[y0:y1, x0:x1]
        recortes_rgb.append(recorte)
        base = os.path.splitext(nombre)[0]
        Image.fromarray(recorte).save(
            os.path.join(carpeta_salida, f"{base}_recorte_{x0}_{y0}_{tam}.png")
        )

    resultados_txt = [f"Región capturada: x[{x0}:{x1}] y[{y0}:{y1}] tamaño {tam}x{tam}\n"]
    filas_csv = []  # una fila por track (excepto GT), para el CSV/XLSX
    aviso_lineas = ["Captura realizada con éxito"]

    if idx_gt is not None:
        gt_recorte = recortes_rgb[idx_gt]
        for i, (recorte, nombre) in enumerate(zip(recortes_rgb, nombres_archivos)):
            if i == idx_gt:
                continue
            m = calcular_metricas(recorte, gt_recorte)
            linea = f"{nombre} vs {nombres_archivos[idx_gt]} -> PSNR {m['psnr']:.2f} dB | SSIM {m['ssim']:.4f} | MAE {m['mae']:.4f}"
            print(linea)
            resultados_txt.append(linea)
            filas_csv.append({
                "track": nombre,
                "gt": nombres_archivos[idx_gt],
                "x0": x0, "y0": y0, "x1": x1, "y1": y1, "tam": tam,
                "psnr_db": round(m["psnr"], 4),
                "ssim": round(m["ssim"], 4),
                "mae": round(m["mae"], 4),
            })
            aviso_lineas.append(f"{nombre}: PSNR {m['psnr']:.2f}dB SSIM {m['ssim']:.4f} MAE {m['mae']:.4f}")
    else:
        linea = "Sin ground truth detectado: no se calculan métricas, solo se guardan los recortes."
        print(linea)
        resultados_txt.append(linea)
        aviso_lineas.append("Sin GT: solo se guardaron los recortes")

    with open(os.path.join(carpeta_salida, "metricas.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(resultados_txt))

    if filas_csv:
        campos = ["track", "gt", "x0", "y0", "x1", "y1", "tam", "psnr_db", "ssim", "mae"]
        ruta_csv = os.path.join(carpeta_salida, "metricas.csv")
        with open(ruta_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=campos)
            writer.writeheader()
            writer.writerows(filas_csv)

        try:
            from openpyxl import Workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "metricas"
            ws.append(campos)
            for fila in filas_csv:
                ws.append([fila[c] for c in campos])
            wb.save(os.path.join(carpeta_salida, "metricas.xlsx"))
        except ImportError:
            print("[Aviso] openpyxl no está instalado: se omitió metricas.xlsx (queda metricas.csv).")

    print(f"[OK] Captura guardada en: {carpeta_salida}\n")
    mostrar_aviso(aviso_lineas)


# ==========================================================================
# EVENTOS DE MOUSE
# ==========================================================================


def coords_pantalla_a_imagen(x, y, clamp=False):
    """x,y: coordenadas de pantalla dentro de la fila de paneles (offset de
    la barra de botones ya restado por el llamador). Usa la geometría del
    pilar (`estado["geo"]`, `recorte_x0/x1`) calculada por renderizar_frame
    para este mismo frame — misma fuente de verdad para dibujar e interpretar
    el mouse, sin desfase posible.

    Horizontalmente el panel SIEMPRE está lleno de contenido (no hay
    letterbox lateral en el caso normal), así que x siempre cae dentro.
    Verticalmente puede haber letterbox (geo['off_y'] > 0): si el punto cae
    ahí y clamp=False, se retorna None (para mover el cuadro o hacer click);
    si clamp=True, se recorta al borde de imagen más cercano (para anclar
    el zoom incluso apuntando al letterbox)."""
    panel_w = estado["panel_w"]
    geo = estado.get("geo")
    if panel_w <= 0 or geo is None:
        return None

    x0 = estado["recorte_x0"]
    x1 = estado["recorte_x1"]
    off_y = geo["off_y"]
    dib_h = max(1, geo["dib_h"])

    px_local = x % panel_w

    dentro = (0 <= px_local < panel_w) and (off_y <= y < off_y + dib_h)
    if not dentro and not clamp:
        return None

    px_final = float(np.clip(px_local, 0, panel_w))
    py_final = float(np.clip(y, off_y, off_y + dib_h))

    escala_x = (x1 - x0) / max(1, panel_w)
    escala_y = geo["alto_recorte"] / dib_h
    x_img = x0 + px_final * escala_x
    y_img = geo["vy0_recorte"] + (py_final - off_y) * escala_y
    return x_img, y_img


def on_mouse(event, x, y, flags, param):
    # la barra de botones ocupa los primeros ALTO_BARRA_BOTONES píxeles de la
    # ventana: los clicks ahí se resuelven contra los botones.
    if y < ALTO_BARRA_BOTONES:
        if event == cv2.EVENT_LBUTTONDOWN:
            click_en_boton(x, y)
        return

    if datos["n_tracks"] == 0:
        return

    y_paneles = y - ALTO_BARRA_BOTONES

    if event == cv2.EVENT_MOUSEMOVE:
        if estado["panning"] and estado["pan_start_mouse"] is not None:
            # Arrastrando con el botón derecho: se mueve la VISTA
            # (vx0, vy_centro), nunca el cuadro rojo (cx, cy).
            dx_pantalla = x - estado["pan_start_mouse"][0]
            dy_pantalla = y_paneles - estado["pan_start_mouse"][1]
            geo = estado.get("geo")
            if geo is not None:
                panel_w = max(1, estado["panel_w"])
                x0r, x1r = estado["recorte_x0"], estado["recorte_x1"]
                escala_x = (x1r - x0r) / panel_w
                escala_y = geo["alto_recorte"] / max(1, geo["dib_h"])
                estado["vx0"] = estado["pan_start_view"][0] - dx_pantalla * escala_x
                estado["vy_centro"] = estado["pan_start_view"][1] - dy_pantalla * escala_y
        else:
            # Movimiento sin arrastrar: solo se desplaza el cuadro rojo
            # (cx, cy); la vista (vx0, vy_centro) no cambia, para que la
            # imagen quede quieta mientras se apunta la región a capturar.
            coords = coords_pantalla_a_imagen(x, y_paneles, clamp=False)
            if coords is not None:
                estado["cx"], estado["cy"] = coords

    elif event == cv2.EVENT_LBUTTONDOWN:
        coords = coords_pantalla_a_imagen(x, y_paneles, clamp=False)
        if coords is not None:
            estado["cx"], estado["cy"] = coords
            capturar()

    elif event == cv2.EVENT_RBUTTONDOWN:
        estado["panning"] = True
        estado["pan_start_mouse"] = (x, y_paneles)
        estado["pan_start_view"] = (estado["vx0"], estado["vy_centro"])

    elif event == cv2.EVENT_RBUTTONUP:
        estado["panning"] = False
        estado["pan_start_mouse"] = None
        estado["pan_start_view"] = None

    elif event == cv2.EVENT_MOUSEWHEEL:
        subiendo = flags > 0
        ctrl_presionado = flags & cv2.EVENT_FLAG_CTRLKEY

        if ctrl_presionado:
            delta = PASO_ZOOM_CUADRO if subiendo else -PASO_ZOOM_CUADRO
            estado["tam"] = max(TAMANO_MINIMO_CUADRO, estado["tam"] + delta)
        else:
            W, H = datos["W"], datos["H"]
            factor = FACTOR_ZOOM_IMAGEN if subiendo else 1.0 / FACTOR_ZOOM_IMAGEN

            # El zoom se ancla en el punto de imagen bajo el cursor. Se usa
            # clamp=True porque el cursor puede estar sobre la franja negra
            # (letterbox vertical, si la hay), en cuyo caso se ancla al borde
            # de imagen más cercano en vez de ignorarse.
            centro_x, centro_y = coords_pantalla_a_imagen(x, y_paneles, clamp=True)

            # Modelo "pilar": solo zoom_w (ancho del recorte horizontal) es
            # estado explícito. El ancho SIEMPRE llena el panel, así que basta
            # con reducir/ampliar zoom_w para hacer zoom in/out; el alto
            # visible se deriva cada frame de esa escala en
            # calcular_geometria_pilar, por lo que nunca puede haber un
            # desfase entre "cuánto se ve" y "cuánto se dibuja".
            nuevo_zoom_w = float(np.clip(estado["zoom_w"] * factor, ZOOM_W_MINIMO, W))

            # anclaje horizontal: el punto bajo el cursor queda fijo en pantalla
            frac_x = (centro_x - estado["vx0"]) / max(1e-6, estado["zoom_w"])
            estado["vx0"] = centro_x - frac_x * nuevo_zoom_w
            estado["zoom_w"] = nuevo_zoom_w

            # anclaje vertical: mueve el centro de la VISTA (vy_centro), NUNCA
            # el cuadro rojo (cy), para que el zoom se sienta centrado en el
            # cursor sin arrastrar la posición del cuadro de captura.
            estado["vy_centro"] = centro_y


# ==========================================================================
# MODO BATCH: recalcula PSNR, SSIM y MAE de las regiones ya definidas, para
# todas las variantes, sin abrir la ventana. Las coordenadas de cada región
# se leen de los archivos metricas_1.txt a metricas_9.txt (y metricas.txt, si
# existe) que generó el modo interactivo. La salida tiene la misma estructura
# que capturar(): una carpeta capturas/NN/ por región, con los recortes en
# PNG, metricas.txt, metricas.csv y, si openpyxl está instalado, metricas.xlsx.
#
# Uso (desde la carpeta de trabajo):
#   python comparador_regiones.py --batch
#
# La carpeta desde la que se ejecuta debe contener:
#   - los archivos metricas_N.txt con las coordenadas de cada región;
#   - una subcarpeta por escena (01, 02, 03) con el GT, el cuadro 1 y la
#     captura con TAA a 1080p, y las reconstrucciones de las ocho variantes,
#     con los nombres que indica VARIANTES.
# ==========================================================================

CARPETA_POR_ESCENA = {1: "01", 2: "02", 3: "03"}

# Variantes a evaluar contra el GT de cada escena. El nombre de archivo se
# arma reemplazando {esc} por el número de escena (1,2,3) y {n} por ese
# mismo número con dos dígitos (01,02,03).
VARIANTES = [
    "eval_escena{esc}_posicion_1_frame1_1080p.png",
    "eval_escena{esc}_posicion_1_taa540p_1080p.png",
    "sr_espcn_1frame_v1_escena{n}.png",
    "sr_espcn_1frame_v2_escena{n}.png",
    "sr_espcn_1frame_v3_escena{n}.png",
    "sr_espcn_1frame_v4_escena{n}.png",
    "sr_espcn_4frame_v1_escena{n}.png",
    "sr_espcn_4frame_v2_escena{n}.png",
    "sr_espcn_4frame_v3_escena{n}.png",
    "sr_espcn_4frame_v4_escena{n}.png",
]


def parsear_region_desde_archivo(ruta_txt):
    """
    Lee un archivo metricas_N.txt (o metricas.txt), con el formato que escribe
    capturar(), y devuelve (x0, x1, y0, y1, escena): los límites de la región
    en píxeles de la imagen a 1080p y el número de escena, que se deduce del
    nombre del archivo GT citado en el texto.
    """
    with open(ruta_txt, "r", encoding="utf-8") as f:
        contenido = f.read()
    m = re.search(r"x\[(\d+):(\d+)\]\s*y\[(\d+):(\d+)\]", contenido)
    if not m:
        raise ValueError(f"No se pudo leer la región desde: {ruta_txt}")
    x0, x1, y0, y1 = (int(v) for v in m.groups())
    m_esc = re.search(r"eval_escena(\d)_", contenido)
    if not m_esc:
        raise ValueError(f"No se pudo determinar la escena en: {ruta_txt}")
    escena = int(m_esc.group(1))
    return x0, x1, y0, y1, escena


def siguiente_carpeta_captura_batch():
    """
    Crea la carpeta de capturas si no existe. En el modo por lotes, cada
    región se guarda en la subcarpeta que corresponde a su posición en la
    lista ordenada de archivos de región (01, 02, ...), en lugar de la
    siguiente carpeta libre.
    """
    os.makedirs(CARPETA_CAPTURAS, exist_ok=True)


def modo_batch(carpeta_raiz):
    # Procesa cada archivo de región en orden alfabético: lee sus coordenadas,
    # recorta el GT y cada variante, calcula las métricas y escribe los
    # archivos de salida de esa región.
    archivos_region = sorted(
        glob.glob(os.path.join(carpeta_raiz, "metricas_*.txt"))
        + glob.glob(os.path.join(carpeta_raiz, "metricas.txt"))
    )
    if not archivos_region:
        print("[Error] No se encontraron metricas_*.txt en la carpeta raíz.")
        return

    siguiente_carpeta_captura_batch()

    for idx_region, ruta_region_origen in enumerate(archivos_region, start=1):
        nombre_origen = os.path.basename(ruta_region_origen)
        x0, x1, y0, y1, escena = parsear_region_desde_archivo(ruta_region_origen)
        n = f"{escena:02d}"
        tam_x, tam_y = x1 - x0, y1 - y0
        carpeta_escena_origen = os.path.join(carpeta_raiz, CARPETA_POR_ESCENA[escena])
        ruta_gt = os.path.join(carpeta_escena_origen, f"eval_escena{escena}_posicion_1_gt_1080p.png")
        if not os.path.exists(ruta_gt):
            print(f"[Aviso] GT no encontrado para escena {n}: {ruta_gt}. Se omite {nombre_origen}.")
            continue

        # carpeta de salida capturas/NN/, igual formato que capturar()
        carpeta_salida = os.path.join(CARPETA_CAPTURAS, f"{idx_region:02d}")
        os.makedirs(carpeta_salida, exist_ok=True)

        gt_rgb = np.array(Image.open(ruta_gt).convert("RGB"))
        gt_recorte = gt_rgb[y0:y1, x0:x1]
        # el GT también se guarda como recorte, igual que hace capturar()
        base_gt = os.path.splitext(os.path.basename(ruta_gt))[0]
        Image.fromarray(gt_recorte).save(
            os.path.join(carpeta_salida, f"{base_gt}_recorte_{x0}_{y0}_{tam_x}.png")
        )

        print(f"\n=== capturas/{idx_region:02d} <- {nombre_origen} (escena {n}) "
              f"— x[{x0}:{x1}] y[{y0}:{y1}] ===")
        resultados_txt = [f"Región capturada: x[{x0}:{x1}] y[{y0}:{y1}] tamaño {tam_x}x{tam_y}\n"]
        filas_csv = []

        for patron in VARIANTES:
            nombre_archivo = patron.format(esc=escena, n=n)
            ruta_img = os.path.join(carpeta_escena_origen, nombre_archivo)
            if not os.path.exists(ruta_img):
                print(f"  [omitido] no existe: {nombre_archivo}")
                continue
            img_rgb = np.array(Image.open(ruta_img).convert("RGB"))
            recorte = img_rgb[y0:y1, x0:x1]
            if recorte.shape != gt_recorte.shape:
                print(f"  [ERROR] tamaño de recorte distinto al del GT en {nombre_archivo}: "
                      f"{recorte.shape} vs {gt_recorte.shape}")
                continue

            # guarda el recorte en capturas/NN/, mismo patrón de nombre que capturar()
            base = os.path.splitext(nombre_archivo)[0]
            Image.fromarray(recorte).save(
                os.path.join(carpeta_salida, f"{base}_recorte_{x0}_{y0}_{tam_x}.png")
            )

            m = calcular_metricas(recorte, gt_recorte)
            linea = (f"{nombre_archivo} vs {os.path.basename(ruta_gt)} -> "
                     f"PSNR {m['psnr']:.2f} dB | SSIM {m['ssim']:.4f} | MAE {m['mae']:.4f}")
            print(" ", linea)
            resultados_txt.append(linea)
            filas_csv.append({
                "track": nombre_archivo, "gt": os.path.basename(ruta_gt),
                "x0": x0, "y0": y0, "x1": x1, "y1": y1, "tam": tam_x,
                "psnr_db": round(m["psnr"], 4), "ssim": round(m["ssim"], 4), "mae": round(m["mae"], 4),
            })

        # metricas.txt, mismo formato exacto que escribe capturar()
        with open(os.path.join(carpeta_salida, "metricas.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(resultados_txt))

        # metricas_N.txt: copia idéntica de metricas.txt, para conservar la
        # nomenclatura original (metricas_1.txt, metricas_2.txt, ...) dentro
        # de la propia carpeta de la región, además del genérico metricas.txt.
        nombre_base_region = os.path.splitext(nombre_origen)[0]  # "metricas_1" o "metricas"
        if nombre_base_region != "metricas":
            with open(os.path.join(carpeta_salida, f"{nombre_base_region}.txt"),
                      "w", encoding="utf-8") as f:
                f.write("\n".join(resultados_txt))

        if filas_csv:
            campos = ["track", "gt", "x0", "y0", "x1", "y1", "tam", "psnr_db", "ssim", "mae"]
            with open(os.path.join(carpeta_salida, "metricas.csv"), "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=campos)
                writer.writeheader()
                writer.writerows(filas_csv)
            try:
                from openpyxl import Workbook
                wb = Workbook()
                ws = wb.active
                ws.title = "metricas"
                ws.append(campos)
                for fila in filas_csv:
                    ws.append([fila[c] for c in campos])
                wb.save(os.path.join(carpeta_salida, "metricas.xlsx"))
            except ImportError:
                print("[Aviso] openpyxl no está instalado: se omitió metricas.xlsx (queda metricas.csv).")

        print(f"[OK] capturas/{idx_region:02d}/ generada con {len(filas_csv)} variantes.")


if len(sys.argv) > 1 and sys.argv[1] == "--batch":
    modo_batch(CARPETA_RAIZ)
    sys.exit(0)

# ==========================================================================
# BUCLE PRINCIPAL
# ==========================================================================

rutas_iniciales = cargar_proyecto_por_argumento()
if rutas_iniciales:
    cargar_set_de_imagenes(rutas_iniciales, reset_vista=True)
# si no se pasó un .json por argumento, el programa arranca sin imágenes: la
# ventana se abre igual, mostrando el placeholder hasta que el usuario use
# los botones "Cargar imagenes" o "Abrir proyecto" (o las teclas n/o).

cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
cv2.resizeWindow(WINDOW_NAME, ANCHO_VENTANA_INICIAL, ALTO_VENTANA_INICIAL)
cv2.setMouseCallback(WINDOW_NAME, on_mouse)

print("Comparador listo.")
print(f"Dispositivo de cómputo de métricas: {DEVICE}")

while True:
    try:
        _, _, ancho_ventana, alto_ventana = cv2.getWindowImageRect(WINDOW_NAME)
    except cv2.error:
        ancho_ventana, alto_ventana = ANCHO_VENTANA_INICIAL, ALTO_VENTANA_INICIAL
    ancho_ventana = max(200, ancho_ventana)
    alto_disponible = max(50, alto_ventana - ALTO_FRANJA_TEXTO - ALTO_BARRA_BOTONES)

    frame = renderizar_frame(ancho_ventana, alto_disponible)
    cv2.imshow(WINDOW_NAME, frame)
    key_raw = cv2.waitKeyEx(16)  # waitKeyEx conserva el código completo (necesario
                                 # para distinguir las flechas en Windows, donde
                                 # waitKey()&0xFF colapsa las 4 flechas a 0)
    key = key_raw & 0xFF  # para comparar teclas ASCII normales (q, r, s, a, n, o, 1-9)

    if key == ord('q') or key_raw == 27:
        break
    elif key == ord('r'):
        if datos["n_tracks"] > 0:
            estado["vx0"] = 0.0
            estado["zoom_w"] = float(datos["W"])
            estado["vy_centro"] = datos["H"] / 2
            estado["tam"] = float(TAMANO_INICIAL_CUADRO)
    elif key == ord('s'):
        accion_guardar_proyecto()
    elif key == ord('n'):
        accion_cargar_imagenes_nuevas()
    elif key == ord('o'):
        accion_abrir_proyecto()
    elif key == ord('a'):
        datos["visibles"] = [True] * datos["n_tracks"]
    elif ord('1') <= key <= ord('9'):
        idx_track = key - ord('1')
        if idx_track < datos["n_tracks"]:
            datos["visibles"][idx_track] = not datos["visibles"][idx_track]
    # Flechas del teclado: waitKeyEx en Windows devuelve 2424832 (izq),
    # 2555904 (der), 2490368 (arriba), 2621440 (abajo). En Linux/GTK suele
    # devolver 81/83/82/84 (o variantes con algunos backends).
    elif key_raw in (2424832, 81, 65361):
        estado["cx"] -= PASO_FLECHA
    elif key_raw in (2555904, 83, 65363):
        estado["cx"] += PASO_FLECHA
    elif key_raw in (2490368, 82, 65362):
        estado["cy"] -= PASO_FLECHA
    elif key_raw in (2621440, 84, 65364):
        estado["cy"] += PASO_FLECHA

    if cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
        break

cv2.destroyAllWindows()