# Script para upsamplear/downsamplear Cuadros

Genera las copias a 1080p que la evaluación del TT2 usa como referencia y como baseline.

## Para qué sirve

El protocolo de captura guarda el _ground truth_ a 2160p y la captura con TAA a 540p, pero todas las métricas se calculan a 1080p. Este script crea, junto a cada original, una copia a 1920×1080:

| Entrada | Conversión | Salida |
| --- | --- | --- |
| `*_gt.png` (3840×2160) | Reducción con filtro de caja: cada píxel de salida es el promedio exacto de un bloque de 2×2. Equivale aproximadamente a un supermuestreo de 4x (ver Consideraciones) | `*_gt_1080p.png` |
| `*_taa540p.png` (960×540) | Ampliación por interpolación bicúbica (núcleo de Keys) | `*_taa540p_1080p.png` |

Los archivos originales no se modifican ni se eliminan.

## Requisitos

- Python 3
- Pillow (`pip install pillow`)

## Uso

```
python procesar_resoluciones.py RUTA_DATASET
```

`RUTA_DATASET` es la carpeta que contiene `Entrenamiento` y `Evaluacion`, o cualquier subcarpeta; el script la recorre de forma recursiva.

| Opción | Efecto |
| --- | --- |
| `--dry-run` | Muestra qué archivos se procesarían, sin generar ninguno |
| `--overwrite` | Regenera las copias aunque ya existan (por defecto se omiten) |

Se recomienda ejecutar primero con `--dry-run` para revisar la lista de archivos.

## Funcionamiento

1. Busca de forma recursiva los archivos cuyo nombre termina en `_gt.png` y en `_taa540p.png`, excluyendo las copias a 1080p de ejecuciones anteriores.
2. Por cada archivo, calcula el nombre de salida reemplazando el sufijo (`_gt` por `_gt_1080p`, o `_taa540p` por `_taa540p_1080p`).
3. Si la salida ya existe y no se usó `--overwrite`, la omite.
4. Si la imagen no tiene la resolución esperada, emite un aviso (`[WARN]`) y la procesa igual, para que el problema quede visible sin detener el lote.
5. Guarda la copia en la misma carpeta que el original.

## Consideraciones

- El filtro de caja promedia valores de color ya codificados en sRGB y después del mapeo tonal, no la luz en su escala física. La equivalencia con un supermuestreo hecho dentro del motor es, por eso, aproximada en bordes de alto contraste.
- La copia a 1080p del cuadro de control (`*_frame1_1080p.png`), usada como referencia bicúbica, no la genera este script, sino la celda de evaluación de los _notebooks_ de entrenamiento.
