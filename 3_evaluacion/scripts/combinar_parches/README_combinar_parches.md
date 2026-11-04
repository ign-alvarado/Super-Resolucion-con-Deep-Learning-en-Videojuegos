# Combinar Parches en Grillas

Compone las grillas de imágenes de cada región de interés.

## Para qué sirve

Para cada una de las nueve regiones de interés, reúne en una sola imagen los recortes de las distintas variantes, de modo que puedan compararse lado a lado en el documento. Genera dos grillas por región:

| Grilla | Contenido | Disposición | Uso en el TT2 |
| --- | --- | --- | --- |
| A | 1. _Ground truth_; 2. ESPCN de 1 cuadro, v1; 3. ESPCN de 4 cuadros, v1; 4. cuadro de 540p sin antialiasing, bicúbico a 1080p; 5. cuadro de 540p con TAA, bicúbico a 1080p | 2 filas × 3 columnas; la sexta celda queda en blanco | Grilla A de cada región (Sección 7.4) |
| B | Fila superior: ESPCN de 1 cuadro, v1 a v4. Fila inferior: ESPCN de 4 cuadros, v1 a v4 | 2 filas × 4 columnas | Ilustraciones C2 a C10 del Anexo C |

Cada celda se rotula con un número en su esquina superior izquierda, y la leyenda de cada grilla se imprime en la consola para el pie de figura.

## Requisitos

- Python 3
- Pillow (`pip install pillow`)

## Uso

```
python combinar_parches.py CARPETA_RAIZ
```

`CARPETA_RAIZ` es la carpeta que contiene las subcarpetas `01` a `09`, una por región, con los recortes que genera el comparador de regiones. Si se omite, se usa la carpeta actual. Las grillas se guardan dentro de cada subcarpeta como `combinada_A_XX.png` y `combinada_B_XX.png`.

## Archivos que busca en cada carpeta de región

| Celda | Patrón de nombre |
| --- | --- |
| _Ground truth_ | `*_gt_1080p_recorte_*.png` |
| 1 cuadro v1 / 4 cuadros v1 | `sr_espcn_1frame_v1_*.png` / `sr_espcn_4frame_v1_*.png` |
| 1 cuadro v2 a v4 / 4 cuadros v2 a v4 | `sr_espcn_1frame_vN_*.png` / `sr_espcn_4frame_vN_*.png` |
| 540p sin antialiasing | `*_frame1_1080p_recorte_*.png` |
| 540p con TAA | `*_taa540p_1080p_recorte_*.png` |

Cada patrón debe coincidir con exactamente un archivo. Si no encuentra ninguno o encuentra más de uno, el script informa el error para esa región y continúa con las demás.

## Funcionamiento

1. Recorre las subcarpetas `01` a `09`; las que no existen se omiten con un aviso.
2. Para cada grilla, localiza la imagen de cada celda según su patrón.
3. Dibuja el número de celda sobre cada imagen.
4. Crea un lienzo blanco en el que todas las celdas tienen el tamaño de la imagen más grande, con 8 píxeles de separación, y centra cada imagen en su celda.
5. Guarda la grilla e imprime su tamaño y su leyenda.

## Nota sobre los nombres de archivo

Los patrones de la v1 esperan el sufijo `_v1`, que es la convención del repositorio. Si se trabaja con los nombres originales de la v1, sin sufijo (`sr_espcn_1frame_escena01_...`), hay que reemplazar en `ORDEN_PATRONES_A` y `ORDEN_PATRONES_B` los patrones `sr_espcn_1frame_v1_*.png` y `sr_espcn_4frame_v1_*.png` por `sr_espcn_1frame_[!v]*.png` y `sr_espcn_4frame_[!v]*.png`.
