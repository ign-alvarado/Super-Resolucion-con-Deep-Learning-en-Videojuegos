# Recaptura de las escenas de evaluación

Análisis a posteriori que confirma la causa del defecto de captura detectado con el registro entre pares de cuadros (`1_captura/scripts/desplazamiento_pares`). También reevalúa los modelos ya entrenados con la escena 01 capturada sin el defecto (Anexo E.10 del informe del trabajo de título).

No reemplaza a la evaluación preespecificada y no cambia la clasificación de H1 (la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro).

## Contenido

| Archivo | Contenido |
|---|---|
| `TT2_RECAPTURA_EVALUACION.ipynb` | _Notebook_ (Colab con GPU; 5 a 10 minutos) |
| `resultados/confirmacion.csv` | Parte A: pares de cada corrida de confirmación (espera original y corregida) |
| `resultados/controles.csv` | Parte B: MAE del GT, del TAA y de los cuadros recapturados frente al _dataset_ |
| `resultados/pares_recaptura.csv` | Parte B: pares de las ráfagas recapturadas |
| `resultados/reevaluacion.csv` | Parte C: PSNR, SSIM y MAE de los 14 modelos (los ocho de v1 a v4 y los seis de la serie con rotación), la bicúbica y el TAA, con las capturas originales y con la recaptura |
| `resultados/contrastes.csv` | Parte C: ventaja de la fusión por escena y contraste pareado |
| `resultados/diagnostico_taa.csv` | Diagnóstico a posteriori del TAA |
| `resultados/resumen_recaptura.json` | Resumen y lectura de los criterios |
| `registros/` | Registros de Godot de cada corrida y el resumen del protocolo por escena |

Los resultados corresponden a la segunda ejecución del _notebook_, que incluye el diagnóstico del TAA. Las Partes A a C son idénticas a las de la primera ejecución. La salida guardada de esa corrida aún imprime la numeración anterior de tablas (`Tablas 20 a 22`) en lugar de `Tablas 19 a 21`, mientras que el código del _notebook_ ya usa la numeración final del informe.

## Cómo se obtuvo

1. Las capturas se hicieron en Godot 4.7.1 con Vulkan y una GPU GTX 1050, una interfaz gráfica y una GPU distintas de las del _dataset_ (Direct3D 12 y una GPU integrada). Para este protocolo se ejecutó, en la demo de cada escena de evaluación, una variante de `camera_3d.gd` que encadena en una sola corrida ambas esperas (la original de `version_original/camera_3d.gd` y la corregida de `capture_rig/camera_3d.gd`) y escribe los registros de texto conservados en `registros/`:
   - `Confirmacion/original_r1..r3` (espera original, una iteración de `process_frame`);
   - `Confirmacion/corregido_r1..r3` (espera corregida, dos `RenderingServer.frame_post_draw`);
   - `Recaptura_corregido` (espera corregida).
   El archivo `1_captura/proyecto_godot_captura/capture_rig/camera_3d.gd` del repositorio conserva la versión regular de captura con la espera corregida (sin el bucle de confirmación de siete pasadas).
2. Las copias a 1080p se generaron con `1_captura/scripts/procesar_resoluciones/procesar_resoluciones.py`.
3. El análisis lo hace este _notebook_, que busca `Confirmacion/` y `Recaptura_corregido/` junto a `dataset.zip` en Drive. Usa PyTorch 2.14.1 compilado para CUDA 13.0 (Tabla D2 del informe).

Las imágenes no se incluyen en el repositorio. Están en Kaggle, junto al _dataset_ (ver `dataset/README_dataset.md`), y el repositorio conserva solo los registros de texto de cada captura.

## Criterios (fijados antes de ejecutar) y resultados

| Parte | Criterio | Resultado |
|---|---|---|
| A. Confirmación | Escena 01: causa confirmada si al menos una corrida original es defectuosa y todas las corregidas son correctas | Confirmada: 3 de 3 originales defectuosas, 0 de 3 corregidas. Las corregidas son idénticas entre sí y a la recaptura. Las escenas 02 y 03 no fallaron con ninguna espera |
| B. Controles | GT y TAA recapturados con MAE ≤ 0,5 niveles frente al _dataset_, y ráfagas correctas | No válida, solo por el TAA de la escena 01 (0,93 niveles). El GT (0,30) y las ráfagas cumplen |
| C. Reevaluación | Descriptiva y no comparable, porque la Parte B no se cumplió | La ventaja de la fusión en la escena 01 sube entre 0,16 y 0,19 dB en las 7 ejecuciones (v1 a v4 y las tres semillas de la serie con rotación). La ventaja media de las tres semillas, que el informe usa como mejor estimación disponible, pasa de +0,58 dB [-0,17; +1,34] a +0,61 dB [+0,11; +1,12] |

Con la espera original, el par duplicado cambia en cada captura y no coincide con el del _dataset_ (2-3). Esa variación concuerda con una condición de carrera entre el render y la lectura y no con un error fijo en el desplazamiento.

En la Parte C, el límite inferior del nuevo intervalo (+0,11 dB) sigue bajo la convención ilustrativa de 0,25 dB con que el informe lee los intervalos a posteriori (Sección 7.1.4), y con n = 3 el intervalo es muy sensible a una sola escena.

La escena 03 conserva su captura original en la Parte C, porque su cúpula se eliminó al depurar la captura y su ángulo no puede reproducirse.

### Diagnóstico a posteriori del TAA

Según su regla, fijada antes de ejecutarlo, el resultado es un estado no reproducido, de modo que se descarta que el TAA original estuviera afectado por el defecto de espera. En cambio, el diagnóstico muestra que el TAA no es reproducible entre capturas. Al repetir la captura, los cuadros y el GT salen idénticos, pero el PSNR del TAA varía entre 0,45 y 0,52 dB con cualquiera de las dos esperas. En las escenas 01 y 02, la diferencia entre las redes y el TAA es de ese orden y su signo se invierte al recapturar, así que la posición de las redes frente al TAA no es concluyente.
