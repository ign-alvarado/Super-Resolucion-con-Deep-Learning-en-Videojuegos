# Grillas de las regiones de interés

`combinar_parches.py` compone las grillas de imágenes de cada región de interés.

## Para qué sirve

Para cada una de las nueve regiones de interés, reúne en una sola imagen los recortes de las distintas variantes, de modo que puedan compararse lado a lado en el Anexo C del informe del trabajo de título. Genera dos grillas por región:

| Grilla | Contenido | Disposición | Uso en el informe |
| --- | --- | --- | --- |
| A | 1. _Ground truth_; 2. ESPCN de 1 cuadro, v1; 3. ESPCN de 4 cuadros, v1; 4. cuadro de 540p sin antialiasing, bicúbico a 1080p; 5. cuadro de 540p con TAA, bicúbico a 1080p | 2 filas × 3 columnas; la sexta celda queda en blanco | Grilla A de las nueve regiones (Ilustraciones C3, C5, C6, C8, C9, C10, C13, C15 y C17 del Anexo C) |
| B | Fila superior: ESPCN de 1 cuadro, v1 a v4. Fila inferior: ESPCN de 4 cuadros, v1 a v4 | 2 filas × 4 columnas | Grilla B de las regiones 01 y 06 a 09 (Ilustraciones C4, C11, C14, C16 y C18 del Anexo C) |

El _script_ genera la grilla B de las nueve regiones, aunque el informe solo incluye la de cinco. Cada celda se rotula con un número en su esquina superior izquierda, y la leyenda de cada grilla se imprime en la consola para el pie de figura.

## Requisitos

- Python 3
- Pillow (`pip install pillow`)

## Uso

```
python combinar_parches.py CARPETA_RAIZ
```

`CARPETA_RAIZ` es la carpeta que contiene las subcarpetas `01` a `09`, una por región, con los recortes que genera el comparador de regiones. Si se omite, se usa la carpeta actual. Las grillas se guardan dentro de cada subcarpeta como `combinada_A_XX.png` y `combinada_B_XX.png`. En el repositorio se renombraron como `grilla_A_XX.png` y `grilla_B_XX.png` y están en `3_evaluacion/regiones/<región>/grillas/`.

## Archivos que busca en cada carpeta de región

| Celda | Patrón de nombre |
| --- | --- |
| _Ground truth_ | `*_gt_1080p_recorte_*.png` |
| 1 cuadro v1 / 4 cuadros v1 | `sr_espcn_1frame_v1_*.png` / `sr_espcn_4frame_v1_*.png` |
| 1 cuadro v2 a v4 / 4 cuadros v2 a v4 | `sr_espcn_1frame_vN_*.png` / `sr_espcn_4frame_vN_*.png` |
| 540p sin antialiasing | `*_frame1_1080p_recorte_*.png` |
| 540p con TAA | `*_taa540p_1080p_recorte_*.png` |

Cada patrón debe coincidir con exactamente un archivo. Si no encuentra ninguno o encuentra más de uno, el _script_ informa el error para esa región y continúa con las demás.

## Funcionamiento

1. Recorre las subcarpetas `01` a `09` y omite con un aviso las que no existen.
2. Para cada grilla, localiza la imagen de cada celda según su patrón.
3. Dibuja el número de celda sobre cada imagen.
4. Crea un lienzo blanco en el que todas las celdas tienen el tamaño de la imagen más grande, con 8 píxeles de separación, y centra cada imagen en su celda.
5. Guarda la grilla e imprime su tamaño y su leyenda.

## Nombres de archivo de la v1

Los patrones de la v1 esperan el sufijo `_v1`, que es la convención del repositorio. Para trabajar con los nombres originales de la v1, sin sufijo (`sr_espcn_1frame_escena01_...`), hay que reemplazar en `ORDEN_PATRONES_A` y `ORDEN_PATRONES_B` los patrones `sr_espcn_1frame_v1_*.png` y `sr_espcn_4frame_v1_*.png` por `sr_espcn_1frame_[!v]*.png` y `sr_espcn_4frame_[!v]*.png`.
