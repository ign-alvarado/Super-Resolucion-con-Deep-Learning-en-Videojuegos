# Recaptura de las escenas de evaluación

Análisis a posteriori que **confirma la causa** del defecto de captura detectado en `1_captura/scripts/desplazamiento_pares`. También **re-evalúa** los modelos ya entrenados con la escena 01 capturada sin el defecto.

No reemplaza a la evaluación preespecificada y no cambia la clasificación de H1.

## Contenido

| Archivo | Contenido |
|---|---|
| `TT2_RECAPTURA_EVALUACION.ipynb` | Notebook (Colab con GPU; 5 a 10 minutos) |
| `resultados/confirmacion.csv` | Parte A: pares de cada corrida de confirmación (espera original y corregida) |
| `resultados/controles.csv` | Parte B: MAE de GT, TAA y cuadros recapturados frente al dataset |
| `resultados/pares_recaptura.csv` | Parte B: pares de las ráfagas recapturadas |
| `resultados/reevaluacion.csv` | Parte C: PSNR, SSIM y MAE de los 14 modelos, la bicúbica y el TAA, con las capturas originales y con la recaptura |
| `resultados/contrastes.csv` | Parte C: ventaja de la fusión por escena y contraste pareado |
| `resultados/diagnostico_taa.csv` | Diagnóstico a posteriori del TAA |
| `resultados/resumen_recaptura.json` | Resumen y lectura de los criterios |
| `registros/` | Registros de Godot de cada corrida y el resumen del protocolo por escena |

Los resultados corresponden a la segunda ejecución del notebook, que incluye el diagnóstico del TAA. Las Partes A a C son idénticas a las de la primera ejecución.

## Cómo se obtuvo

1. **Captura** (Godot 4.7.1, Vulkan, GTX 1050). Con `capture_rig/camera_3d.gd` corregido, en la demo de cada escena de evaluación: F5, número de escena y "Comenzar captura". Una sola ejecución genera:
   - `Confirmacion/original_r1..r3` (espera original);
   - `Confirmacion/corregido_r1..r3` (espera corregida);
   - `Recaptura_corregido`.
2. **Procesamiento a 1080p** con `1_captura/scripts/procesar_resoluciones/procesar_resoluciones.py`.
3. **Análisis** con este notebook. Busca `Confirmacion/` y `Recaptura_corregido/` junto a `dataset.zip` en Drive.

**Las imágenes no se incluyen en el repositorio,** igual que el dataset (ver `dataset/README_dataset.md`). Se distribuyen junto a él.

## Criterios (fijados antes de ejecutar) y resultados

| Parte | Criterio | Resultado |
|---|---|---|
| A. Confirmación | Escena 01: causa confirmada si al menos una corrida original es defectuosa y todas las corregidas son correctas | **Confirmada:** 3 de 3 originales defectuosas, 0 de 3 corregidas. Las corregidas son idénticas entre sí. Las escenas 02 y 03 no fallaron con ninguna espera |
| B. Controles | GT y TAA recapturados con MAE ≤ 0,5 niveles frente al dataset, y ráfagas correctas | **No válida,** solo por el TAA de la escena 01 (0,93 niveles). El GT (0,30) y las ráfagas cumplen |
| C. Re-evaluación | Descriptiva y no comparable (la Parte B falló) | La ventaja de la fusión en la escena 01 sube entre +0,16 y +0,19 dB en las 7 ejecuciones. La mejor estimación (semillas 42 a 44) pasa de +0,58 dB [−0,17; +1,34] a +0,61 dB [+0,11; +1,12] |

**Diagnóstico a posteriori del TAA:** el TAA no es reproducible entre capturas.

- Los cuadros y el GT salen idénticos al repetir la captura, pero el PSNR del TAA varía unos 0,45 dB con cualquiera de las dos esperas.
- En las escenas 01 y 02, la posición de las redes frente al TAA no es concluyente.

La escena 03 conserva su captura original en la Parte C. Su cúpula se eliminó al depurar la captura y su ángulo no puede reproducirse.
