"""
Compone las grillas comparativas de cada región de interés,
a partir de los recortes que genera el comparador de regiones
(comparador_regiones.py, en modo interactivo o por lotes).

Para cada carpeta de región (01 a 09) genera dos imágenes:

GRILLA A: ejecución principal (v1) frente a los comparadores
    Fila 1:  GT | ESPCN 1 cuadro v1 | ESPCN 4 cuadros v1
    Fila 2:  540p sin antialiasing (bicúbico a 1080p) | 540p con TAA (bicúbico a 1080p)
    Salida:  combinada_A_XX.png (2 filas x 3 columnas; la última celda queda en blanco)

GRILLA B: las cuatro ejecuciones de ambas variantes, sin el GT
    Fila 1:  ESPCN 1 cuadro v1 | v2 | v3 | v4
    Fila 2:  ESPCN 4 cuadros v1 | v2 | v3 | v4
    Salida:  combinada_B_XX.png (2 filas x 4 columnas)

Cada celda se rotula con un número, y la correspondencia entre números e
imágenes se imprime en la consola para copiarla al pie de cada figura.

Uso:
    python combinar_parches.py [carpeta_raiz]

carpeta_raiz es la carpeta que contiene las subcarpetas 01 a 09 (por defecto,
la carpeta actual). Las grillas se guardan dentro de cada subcarpeta.
"""

import sys
import glob
import os
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Patrones de búsqueda (glob), uno por celda de cada grilla. El orden de cada
# lista es el orden de lectura: fila 1 de izquierda a derecha, luego fila 2.
# Cada patrón debe coincidir con exactamente un archivo de la carpeta.
# ---------------------------------------------------------------------------

# Recorte del ground truth.
PATRON_GT = "*_gt_1080p_recorte_*.png"

# --- Grilla A: GT, ejecución principal (v1) y comparadores ---
# Los archivos de la v1 llevan el sufijo "_v1" en el repositorio.
ORDEN_PATRONES_A = [
    PATRON_GT,                            # 1. Ground truth
    "sr_espcn_1frame_v1_*.png",           # 2. ESPCN 1 cuadro v1
    "sr_espcn_4frame_v1_*.png",           # 3. ESPCN 4 cuadros v1
    "*_frame1_1080p_recorte_*.png",       # 4. Low-res 540p sin AA, bicúbico a 1080p
    "*_taa540p_1080p_recorte_*.png",      # 5. Low-res 540p con TAA, a 1080p
]
COLUMNAS_A = 3   # 5 imágenes en 3 columnas: la sexta celda queda en blanco

# --- Grilla B: las cuatro ejecuciones de ambas variantes, sin GT ---
ORDEN_PATRONES_B = [
    "sr_espcn_1frame_v1_*.png",    # 1c v1
    "sr_espcn_1frame_v2_*.png",    # 1c v2
    "sr_espcn_1frame_v3_*.png",    # 1c v3
    "sr_espcn_1frame_v4_*.png",    # 1c v4
    "sr_espcn_4frame_v1_*.png",    # 4c v1
    "sr_espcn_4frame_v2_*.png",    # 4c v2
    "sr_espcn_4frame_v3_*.png",    # 4c v3
    "sr_espcn_4frame_v4_*.png",    # 4c v4
]
COLUMNAS_B = 4   # fila 1: 1c v1..v4 | fila 2: 4c v1..v4

MARGEN = 8             # separación en píxeles entre celdas
FUENTE_TAMANO = 38     # tamaño de fuente del número de cada celda
PADDING_ETIQUETA = 6   # margen interno del recuadro del número

# Cada celda se rotula con un número en lugar de su nombre: un número ocupa
# poco espacio y no tapa contenido aunque el recorte sea angosto. La leyenda
# de cada grilla se imprime en la consola para el pie de figura.
LEYENDA_A = ["GT", "1c v1", "4c v1", "540p sin AA (bicúbico a 1080p)", "540p TAA (a 1080p)"]
LEYENDA_B = ["1c v1", "1c v2", "1c v3", "1c v4", "4c v1", "4c v2", "4c v3", "4c v4"]


def encontrar_imagen(carpeta, patron, opcional=False):
    """
    Devuelve la ruta del único archivo de la carpeta que coincide con el
    patrón. Si hay más de uno, lanza un error para evitar elegir una imagen
    equivocada. Si no hay ninguno, devuelve None cuando opcional=True, y
    lanza un error en caso contrario.
    """
    candidatos = sorted(glob.glob(os.path.join(carpeta, patron)))
    if len(candidatos) == 0:
        if opcional:
            return None
        raise FileNotFoundError(f"No se encontro ningun archivo con el patron '{patron}' en {carpeta}")
    if len(candidatos) > 1:
        raise RuntimeError(
            f"Se encontraron {len(candidatos)} archivos con el patron '{patron}' en {carpeta}: {candidatos}\n"
            f"Ajusta el patron para que sea mas especifico."
        )
    return candidatos[0]


def obtener_fuente(tamano):
    """Carga una fuente TrueType en negrita de Linux o Windows; si no encuentra ninguna, usa la de Pillow."""
    rutas_posibles = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for ruta in rutas_posibles:
        if os.path.exists(ruta):
            return ImageFont.truetype(ruta, tamano)
    return ImageFont.load_default()


def dibujar_numero(img, numero, fuente):
    """
    Dibuja el número de celda en la esquina superior izquierda de la imagen,
    en blanco sobre un recuadro negro semitransparente, y devuelve la imagen
    resultante en modo RGBA.
    """
    img = img.convert("RGBA")
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    texto = str(numero)
    bbox = draw.textbbox((0, 0), texto, font=fuente)
    ancho_txt = bbox[2] - bbox[0]
    alto_txt = bbox[3] - bbox[1]

    ancho_rotulo = ancho_txt + PADDING_ETIQUETA * 2
    alto_rotulo = alto_txt + PADDING_ETIQUETA * 2

    x1, y1 = 0, 0
    x2, y2 = ancho_rotulo, alto_rotulo

    draw.rectangle([x1, y1, x2, y2], fill=(0, 0, 0, 160))   # opacidad 160 de 255

    # Se resta el origen del recuadro del texto, porque algunas fuentes lo
    # desplazan respecto del punto de dibujo.
    tx = x1 + PADDING_ETIQUETA - bbox[0]
    ty = y1 + PADDING_ETIQUETA - bbox[1]
    draw.text((tx, ty), texto, font=fuente, fill=(255, 255, 255, 255))

    return Image.alpha_composite(img, overlay)


def celda_vacia(ancho, alto):
    """Celda en blanco del tamaño indicado."""
    return Image.new("RGB", (ancho, alto), (255, 255, 255))


def combinar_grilla(carpeta, nombre_carpeta, sufijo, orden_patrones, leyenda, columnas):
    """
    Arma una grilla con las imágenes que indican los patrones, numera cada
    celda y la guarda como combinada_{sufijo}_{nombre_carpeta}.png en la
    misma carpeta. Todas las celdas tienen el tamaño de la imagen más grande,
    y cada imagen se centra en su celda. Imprime la leyenda de la grilla.
    """
    rutas = [encontrar_imagen(carpeta, patron) for patron in orden_patrones]
    imagenes = [Image.open(r).convert("RGB") for r in rutas]

    fuente = obtener_fuente(FUENTE_TAMANO)
    imagenes_numeradas = [
        dibujar_numero(img, i + 1, fuente).convert("RGB")
        for i, img in enumerate(imagenes)
    ]

    filas = -(-len(imagenes_numeradas) // columnas)  # división entera redondeada hacia arriba
    ancho_celda = max(img.width for img in imagenes_numeradas)
    alto_celda = max(img.height for img in imagenes_numeradas)

    ancho_total = ancho_celda * columnas + MARGEN * (columnas - 1)
    alto_total = alto_celda * filas + MARGEN * (filas - 1)

    lienzo = Image.new("RGB", (ancho_total, alto_total), (255, 255, 255))

    for idx, img in enumerate(imagenes_numeradas):
        fila = idx // columnas
        col = idx % columnas
        x = col * (ancho_celda + MARGEN) + (ancho_celda - img.width) // 2
        y = fila * (alto_celda + MARGEN) + (alto_celda - img.height) // 2
        lienzo.paste(img, (x, y))

    salida = os.path.join(carpeta, f"combinada_{sufijo}_{nombre_carpeta}.png")
    lienzo.save(salida)
    print(f"OK -> {salida}  ({ancho_total}x{alto_total})")
    print("     Leyenda: " + " | ".join(f"{i+1}={nom}" for i, nom in enumerate(leyenda)))


def combinar_carpeta(carpeta, nombre_carpeta):
    """Genera las grillas A y B de una carpeta de región."""
    combinar_grilla(carpeta, nombre_carpeta, "A", ORDEN_PATRONES_A, LEYENDA_A, COLUMNAS_A)
    combinar_grilla(carpeta, nombre_carpeta, "B", ORDEN_PATRONES_B, LEYENDA_B, COLUMNAS_B)


def main():
    # Recorre las subcarpetas 01 a 09; un error en una región se informa y no
    # detiene las demás.
    raiz = sys.argv[1] if len(sys.argv) > 1 else "."

    carpetas = [f"{i:02d}" for i in range(1, 10)]
    for nombre in carpetas:
        carpeta = os.path.join(raiz, nombre)
        if not os.path.isdir(carpeta):
            print(f"AVISO: no existe la carpeta {carpeta}, se omite.")
            continue
        try:
            combinar_carpeta(carpeta, nombre)
        except Exception as e:
            print(f"ERROR en carpeta {carpeta}: {e}")


if __name__ == "__main__":
    main()