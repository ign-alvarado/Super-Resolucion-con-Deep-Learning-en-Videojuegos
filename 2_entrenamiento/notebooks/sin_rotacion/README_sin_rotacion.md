# Sensibilidad sin rotación en el aumento de datos

Estos _notebooks_ repiten ambas variantes con tres semillas y el aumento de datos limitado al espejado horizontal. Es un análisis a posteriori y descriptivo, ajeno al contraste de H1 (Secciones 7.5.2 y 7.5.3 y Anexos E.2 y E.3 del informe del trabajo de título). H1 es la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro.

## Configuración

Parte de la configuración de la v3, con 10.000 muestras por época, paciencia de 10 épocas y el mecanismo de reducción de la tasa de aprendizaje corregido. Cambian tres aspectos: el aumento de datos se limita al espejado horizontal, sin rotación, los datos se precargan en memoria (RAM para el control y VRAM para la variante de cuatro cuadros) y PyTorch 2.11.0 está compilado para CUDA 13.0, frente a CUDA 12.8 en la v3. Se entrenó en Google Colab con una Tesla T4.

## Semillas

La semilla de entrenamiento es 42, 43 o 44 y fija la inicialización, los recortes, el espejado y el orden de los lotes. La partición entre entrenamiento y validación es la misma en las tres corridas, fijada con la semilla 42. Los archivos sin sufijo corresponden a la semilla 42, y los de las semillas 43 y 44 llevan `_s43` y `_s44`. No se renombraron porque `TT2_MF_SINROT_S44` los carga por ese nombre.

## Orden de ejecución

1. `TT2_SF_SINROT` y `TT2_MF_SINROT` (semilla 42).
2. `TT2_SF_SINROT_S43` y `TT2_SF_SINROT_S44`.
3. `TT2_MF_SINROT_S43` y `TT2_MF_SINROT_S44`. El último aplica el criterio de las tres semillas y guarda `mf_sinrot_semillas_resumen.json`.

El _notebook_ `TT2_MF_SINROT_S43` se reanudó después de terminar el entrenamiento y no muestra el registro por época, que está en `historial_4frame_sinrot_s43.csv`.

## Criterios fijados antes de ejecutar

Están descritos en el encabezado de cada _notebook_.

- Para el control, la rotación contribuye al resultado si la versión sin rotación mejora en más de 0,10 dB la diferencia del control de la v3 con la bicúbica, tanto en evaluación como sobre las 500 imágenes de entrenamiento.
- Para el par de variantes, promediando la diferencia de cada escena sobre las tres semillas, la ventaja de la fusión se mantiene si la media es de +0,42 dB o más y positiva en las tres escenas, se reduce si queda entre 0 y +0,42 dB y desaparece si es de 0 dB o menos.

## Resultados

En evaluación, el control sin rotación supera a la bicúbica por +0,39, +0,38 y +0,32 dB con las semillas 42, 43 y 44, frente a +0,01 dB del control de la v3, pero sobre las imágenes de entrenamiento sus diferencias son de +0,24, -0,44 y -0,69 dB. El criterio se cumple en una de las tres semillas, de modo que la hipótesis del aumento de datos recibe solo un respaldo parcial.

La diferencia media entre variantes es de -0,46, +0,69 y +0,83 dB según la semilla, con una media de +0,35 dB, así que según el criterio la ventaja se reduce (p de referencia de 0,195). La escena 01 no muestra ventaja en ninguna semilla, y la variante de cuatro cuadros de la semilla 42 muestra indicios de no haber convergido. La variabilidad se concentra en esa variante, cuyo PSNR medio de evaluación varía 1,22 dB entre semillas, frente a 0,07 dB del control.

La salida guardada de los _notebooks_ de cuatro cuadros (`TT2_MF_SINROT`, `TT2_MF_SINROT_S43` y `TT2_MF_SINROT_S44`) aún imprime la numeración anterior de tablas (`Tablas 20 a 22`) en lugar de `Tablas 19 a 21`, mientras que el código ya usa la numeración final del informe.

## Ubicación de las salidas en el repositorio

- _Checkpoints_: `2_entrenamiento/checkpoints/sin_rotacion/`.
- Historiales por época: `2_entrenamiento/historial/sin_rotacion/`.
- Resúmenes JSON y reconstrucciones: `3_evaluacion/resultados/sin_rotacion/resultados/` (y `resumenes_unidos.json` en `3_evaluacion/resultados/sin_rotacion/`), y subcarpetas `Resultados_*` para las imágenes.
