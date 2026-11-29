# Verificación del _dataset_

`validar_dataset.py` verifica la completitud, el formato y la consistencia visual del _dataset_ de captura (Sección 5.6.2 y Anexo A.5 del informe del trabajo de título).

## Para qué sirve

Antes de entrenar, el _dataset_ debe estar libre de errores de captura que puedan contaminar el entrenamiento o la evaluación, como archivos faltantes, resoluciones incorrectas, imágenes corruptas o imágenes de otra escena o posición. El _script_ revisa cada grupo de imágenes y deja un registro cuantitativo de todos ellos, tengan o no problemas.

Un grupo reúne las imágenes que comparten escena, posición de cámara y cúpula:

| Archivo | Entrenamiento | Evaluación |
| --- | --- | --- |
| `_frame1` a `_frame4` (960×540) | Obligatorio | Obligatorio |
| `_gt` (3840×2160) | Obligatorio | Obligatorio |
| `_taa540p` (960×540) | No se usa | Obligatorio |

## Requisitos

- Python 3
- Pillow y NumPy (`pip install pillow numpy`)

## Uso

```
python validar_dataset.py "RUTA_DATASET"
```

`RUTA_DATASET` es la carpeta que contiene `Entrenamiento` y `Evaluacion`.

| Opción | Por defecto | Efecto |
| --- | --- | --- |
| `--reporte` | `reporte_problemas.csv` | Archivo con un problema por fila |
| `--metricas` | `reporte_metricas_por_grupo.csv` | Archivo con las métricas de cada grupo |
| `--resumen` | `reporte_resumen_escena_cupula.csv` | Archivo con estadísticos agregados |
| `--mae-frame` | 20 | Umbral de MAE para señalar un cuadro anómalo dentro de su grupo |
| `--mae-gt` | 35 | Umbral de MAE para el _ground truth_ y la captura con TAA frente al promedio de los cuadros |
| `--hist-corr` | 0,90 | Similitud mínima de histogramas de color |
| `--sin-anomalias` | Desactivada | Omite el análisis visual y solo verifica completitud y formato |

## Funcionamiento

1. Recorre todas las imágenes PNG, ignora las copias a 1080p y agrupa las demás por conjunto, carpeta de la cúpula y nombre base. Un archivo cuyo nombre no sigue la convención se informa como no reconocido.
2. Comprueba que el grupo tenga todos sus archivos y que cada imagen sea PNG con la resolución esperada.
3. Busca anomalías visuales. Reescala todas las imágenes a 960×540 y aplica dos medidas complementarias:
   - el error absoluto medio (MAE) en escala de grises, de 0 a 255, sensible a cualquier diferencia de contenido o de posición;
   - la similitud coseno entre histogramas de color (32 intervalos por canal), que tolera el desplazamiento del _jitter_ porque no depende de la posición de los píxeles, pero reacciona a un cambio de contenido.

   Los cuatro cuadros se comparan entre sí por pares. Un cuadro se señala como anómalo si su MAE promedio frente a los demás supera el umbral y además es más de 1,5 veces la mediana del grupo, una comparación con la mediana que evita que un solo cuadro corrupto haga señalar también a los correctos. El _ground truth_ y la captura con TAA se comparan con el promedio de los cuatro cuadros.
4. Calcula el promedio, el máximo, el mínimo y la desviación estándar poblacional de cada métrica, por escena, por cúpula y por conjunto.

## Salidas

| Archivo | Contenido |
| --- | --- |
| `reporte_problemas.csv` | Conjunto, carpeta, grupo y descripción de cada problema. Se genera aunque no haya problemas |
| `reporte_metricas_por_grupo.csv` | Por grupo, escena, posición, cúpula, número de problemas y métricas (`frame_mae_max`, `frame_mae_prom`, `frame_hist_min`, `gt_mae`, `gt_hist`, `taa_mae`, `taa_hist`) |
| `reporte_resumen_escena_cupula.csv` | Estadísticos agregados de cada métrica por escena, cúpula y conjunto |

Además, imprime en pantalla los problemas de cada grupo y un resumen final.

## Resultado en el _dataset_

Las salidas de la verificación del _dataset_ están en `1_captura/resultados/validacion_dataset/`. En los 503 grupos no se encontraron problemas de completitud, formato o resolución, ni anomalías visuales, y el MAE medio entre los cuadros de un grupo de entrenamiento fue de 0,98 niveles (Tabla 10 del informe).

## Validación del detector

El criterio basado en la mediana se probó insertando un cuadro negro en un grupo sintético, y solo se señaló el cuadro alterado.

## Limitaciones

Los umbrales por defecto están pensados para detectar errores groseros, como un cuadro negro, corrupto o de otra escena. La verificación no garantiza detectar discrepancias sutiles, como la confusión entre dos posiciones vecinas de una misma cúpula o dos cuadros casi idénticos dentro de una ráfaga. El _script_ no detectó el defecto de captura de la escena de evaluación 01 y de 57 posiciones de entrenamiento, que corresponde a este último caso y se identificó después con el registro entre pares de cuadros (`../desplazamiento_pares`).
