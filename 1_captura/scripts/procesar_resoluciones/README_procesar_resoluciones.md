# Copias a 1080p del _ground truth_ y de la captura con TAA

`procesar_resoluciones.py` genera las copias a 1080p que la evaluación usa como referencia y como comparador.

## Para qué sirve

El protocolo de captura guarda el _ground truth_ a 2160p y la captura con TAA a 540p, pero todas las métricas se calculan a 1080p. El _script_ crea junto a cada original una copia a 1920×1080 (Sección 5.6.1 del informe del trabajo de título):

| Entrada | Conversión | Salida |
| --- | --- | --- |
| `*_gt.png` (3840×2160) | Reducción con filtro de caja, en que cada píxel de salida es el promedio exacto de un bloque de 2×2. Equivale aproximadamente a un supermuestreo de 4x (ver Consideraciones) | `*_gt_1080p.png` |
| `*_taa540p.png` (960×540) | Ampliación por interpolación bicúbica (núcleo de Keys) | `*_taa540p_1080p.png` |

Los archivos originales no se modifican ni se eliminan. El mismo _script_ procesó las imágenes de la recaptura y de las vistas adicionales de las escenas de evaluación (Anexos E.10 y E.14 del informe).

## Requisitos

- Python 3
- Pillow (`pip install pillow`)

## Uso

```
python procesar_resoluciones.py RUTA_DATASET
```

`RUTA_DATASET` es obligatorio y puede ser la carpeta que contiene `Entrenamiento` y `Evaluacion` o cualquier subcarpeta, que el _script_ recorre de forma recursiva. Si la carpeta no existe, termina con un mensaje de error.

| Opción | Efecto |
| --- | --- |
| `--dry-run` | Muestra qué archivos se procesarían, sin generar ninguno |
| `--overwrite` | Regenera las copias aunque ya existan (por defecto se omiten) |

Conviene ejecutar primero con `--dry-run` para revisar la lista de archivos.

## Funcionamiento

1. Busca de forma recursiva los archivos cuyo nombre termina en `_gt.png` y en `_taa540p.png`, excluyendo las copias a 1080p de ejecuciones anteriores.
2. Calcula el nombre de salida de cada archivo reemplazando el sufijo (`_gt` por `_gt_1080p`, o `_taa540p` por `_taa540p_1080p`).
3. Si la salida ya existe y no se usó `--overwrite`, la omite.
4. Si la imagen no tiene la resolución esperada, emite un aviso (`[WARN]`) y la procesa igual, para que el problema quede visible sin detener el lote.
5. Guarda la copia en la misma carpeta que el original.

## Consideraciones

- El filtro de caja promedia valores de color ya codificados en sRGB y posteriores al mapeo tonal, no la luz en su escala física. Por eso la equivalencia con un supermuestreo hecho dentro del motor es aproximada en los bordes de alto contraste.
- La copia a 1080p del cuadro de control (`*_frame1_1080p.png`), que sirve como referencia bicúbica, no la genera este _script_, sino la celda de evaluación de los _notebooks_ de entrenamiento.
