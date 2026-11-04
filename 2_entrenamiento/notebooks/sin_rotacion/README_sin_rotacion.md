# Análisis de sensibilidad sin rotación en el aumento de datos

Análisis a posteriori, descriptivo y ajeno al contraste de H1 (Secciones 7.5.2 y 7.5.3 y Anexos E.2 y E.3 del informe).

**Configuración.** La de la v3, salvo dos cambios: el aumento de datos se limita al espejado horizontal (sin rotación) y los datos se precargan en memoria (RAM para el control, VRAM para la variante de cuatro cuadros). Entrenado en Google Colab con una Tesla T4 y PyTorch 2.11.0 compilado para CUDA 13.0.

**Semillas.** Semilla de entrenamiento 42, 43 o 44 (inicialización, recortes, espejado y orden de los lotes). La partición entrenamiento/validación es la misma en las tres corridas, fijada con la semilla 42. **Los archivos sin sufijo corresponden a la semilla 42**; los de las semillas 43 y 44 llevan `_s43` y `_s44`. No se renombraron, porque `TT2_MF_SINROT_S44` los carga por ese nombre.

**Orden de ejecución.**
1. `TT2_SF_SINROT` y `TT2_MF_SINROT` (semilla 42).
2. `TT2_SF_SINROT_S43`, `TT2_SF_SINROT_S44`.
3. `TT2_MF_SINROT_S43`, `TT2_MF_SINROT_S44`. El último aplica el criterio de las tres semillas y guarda `mf_sinrot_semillas_resumen.json`.

**Ubicación de las salidas en el repositorio.**
- Checkpoints: `2_entrenamiento/checkpoints/sin_rotacion/`.
- Historiales por época: `2_entrenamiento/historial/sin_rotacion/`.
- Resúmenes JSON y reconstrucciones: `3_evaluacion/resultados/sin_rotacion/`.

**Nota.** El notebook `TT2_MF_SINROT_S43` se reanudó después de terminar el entrenamiento y no muestra el registro por época; ese registro está en `historial_4frame_sinrot_s43.csv`.

**Criterios fijados antes de ejecutar** (descritos en el encabezado de cada notebook):
- Control: la rotación contribuye al resultado si la versión sin rotación mejora en más de 0,10 dB la diferencia del control v3 con el bicúbico, tanto en evaluación como sobre las 500 imágenes de entrenamiento.
- Par: la ventaja de la fusión se mantiene (media de +0,42 dB o más y positiva en las tres escenas), se reduce (entre 0 y +0,42 dB) o desaparece (0 dB o menos), promediando la diferencia de cada escena sobre las tres semillas.

**Resultados.**
- Control: supera a la referencia bicúbica en evaluación por +0,39, +0,38 y +0,32 dB con las semillas 42, 43 y 44, frente a +0,01 dB del control de la v3, pero sobre las imágenes de entrenamiento sus diferencias son +0,24, -0,44 y -0,69 dB. El criterio se cumple en una de las tres semillas, de modo que la hipótesis del aumento de datos recibe solo un respaldo parcial.
- Par: la diferencia media entre variantes es -0,46, +0,69 y +0,83 dB según la semilla, con una media de +0,35 dB, así que según el criterio la ventaja se reduce (p de referencia de 0,195). La escena 01 no muestra ventaja en ninguna semilla. La variante de cuatro cuadros de la semilla 42 muestra indicios de no haber convergido.
- La variabilidad se concentra en la variante de cuatro cuadros, cuyo PSNR medio de evaluación varía 1,22 dB entre semillas, frente a 0,07 dB del control.
