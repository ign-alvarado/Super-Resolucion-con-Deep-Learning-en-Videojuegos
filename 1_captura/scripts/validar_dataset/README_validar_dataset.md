# Validacion del Dataset

Verifica la completitud, el formato y la consistencia visual del _dataset_ de captura.

## Para qué sirve

Antes de entrenar, el _dataset_ debe estar libre de errores de captura que puedan contaminar el entrenamiento o la evaluación: archivos faltantes, resoluciones incorrectas, imágenes corruptas o imágenes que pertenecen a otra escena o posición. El script revisa cada grupo de imágenes y deja un registro cuantitativo de todos ellos, tengan o no problemas.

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
| `--sin-anomalias` | — | Omite el análisis visual y solo verifica completitud y formato |

## Funcionamiento

1. **Agrupación.** Recorre todas las imágenes PNG, ignora las copias a 1080p y agrupa las demás por conjunto, carpeta de la cúpula y nombre base. Un archivo con un nombre que no sigue la convención se reporta como no reconocido.
2. **Completitud y formato.** Comprueba que el grupo tenga todos sus archivos y que cada imagen sea PNG con la resolución esperada.
3. **Anomalías visuales.** Reescala todas las imágenes a 960×540 y aplica dos medidas complementarias:
   - el **error absoluto medio (MAE)** en escala de grises, de 0 a 255, sensible a cualquier diferencia de contenido o de posición;
   - la **similitud coseno entre histogramas de color** (32 intervalos por canal), que tolera el desplazamiento del _jitter_ porque no depende de la posición de los píxeles, pero reacciona a un cambio de contenido.

   Los cuatro cuadros se comparan entre sí, por pares. Un cuadro se señala como anómalo si su MAE promedio frente a los demás supera el umbral y además es más de 1,5 veces la mediana del grupo. Comparar con la mediana evita que un solo cuadro corrupto haga señalar también a los correctos. El _ground truth_ y la captura con TAA se comparan con el promedio de los cuatro cuadros.
4. **Agregación.** Calcula promedio, máximo, mínimo y desviación estándar poblacional de cada métrica, por escena, por cúpula y por conjunto.

## Salidas

| Archivo | Contenido |
| --- | --- |
| `reporte_problemas.csv` | Conjunto, carpeta, grupo y descripción de cada problema. Se genera aunque no haya problemas |
| `reporte_metricas_por_grupo.csv` | Por grupo: escena, posición, cúpula, número de problemas y métricas (`frame_mae_max`, `frame_mae_prom`, `frame_hist_min`, `gt_mae`, `gt_hist`, `taa_mae`, `taa_hist`) |
| `reporte_resumen_escena_cupula.csv` | Estadísticos agregados de cada métrica por escena, cúpula y conjunto |

Además, imprime en pantalla los problemas de cada grupo y un resumen final.

## Validación del detector

El criterio basado en la mediana se probó insertando un cuadro negro en un grupo sintético: solo se señaló el cuadro alterado.

## Limitaciones

Los umbrales por defecto están pensados para detectar errores groseros (cuadro negro, corrupto o de otra escena). La verificación no garantiza detectar discrepancias sutiles, como la confusión entre dos posiciones vecinas de una misma cúpula.
