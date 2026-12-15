# Sensibilidad a la semilla con el aumento de datos planificado

Estos _notebooks_ repiten el entrenamiento de ambas variantes con tres semillas y el aumento de datos planificado. Su resultado es la mejor estimación disponible de la ventaja de la fusión, en la que se apoya la lectura principal del informe del trabajo de título (Secciones 7.1.2, 7.3.2 y 8.2 y Anexo E.4).

La ejecución preespecificada (v1) quedó comprometida por el defecto del mecanismo de reducción de la tasa de aprendizaje, que impuso a cada variante un calendario distinto (Sección 6.3.3). Esta serie repite la configuración de la v3, réplica de la v1 con el mecanismo corregido, y se definió a posteriori, con los resultados de v1 a v4 ya conocidos. No reemplaza a la v1 ni modifica la clasificación de H1 (la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro).

## Configuración

Es la de la v3 (10.000 muestras por época, paciencia de 10 épocas y `ReduceLROnPlateau` con `mode='max'`), con el aumento de datos planificado: espejado horizontal al 50 % y rotación de 0, 90, 180 o 270 grados.

Difiere de ella en tres aspectos, por los que la semilla 42 de esta serie no reproduce la v3:

- el método de carga, RAM para el control y VRAM para la variante de cuatro cuadros, como en la v4;
- la semilla de entrenamiento, separada de la de partición;
- la compilación de PyTorch, 2.11.0 para CUDA 13.0, en Google Colab con Tesla T4.

## Semillas

La semilla de entrenamiento es 42, 43 o 44 y fija la inicialización, los recortes, el aumento y el orden de los lotes. La partición entre entrenamiento y validación es la misma en las seis corridas, fijada con la semilla 42. Todos los archivos llevan el sufijo de su semilla (`_s42`, `_s43`, `_s44`).

## Orden de ejecución

`TT2_SF_CONROT_S42`, `TT2_MF_CONROT_S42`, `TT2_SF_CONROT_S43`, `TT2_MF_CONROT_S43`, `TT2_SF_CONROT_S44` y `TT2_MF_CONROT_S44`. Cada _notebook_ de cuatro cuadros usa el control de su misma semilla. Los de las semillas 42 y 43 muestran un agregado parcial, y `TT2_MF_CONROT_S44` aplica el criterio con las tres semillas y guarda el `mf_conrot_semillas_resumen.json` definitivo en `3_evaluacion/resultados/con_rotacion/resultados/`.

## Criterio fijado antes de ejecutar

Está descrito en el encabezado de cada _notebook_. Para cada escena se promedia sobre las tres semillas la diferencia entre la variante de cuatro cuadros y el control de la misma semilla. La ventaja se mantiene si la media de las tres escenas es de +0,42 dB o más y positiva en las tres, se reduce si queda entre 0 y +0,42 dB y desaparece si es de 0 dB o menos.

## Resultado

| Semilla | Escena 01 | Escena 02 | Escena 03 | Media |
| --- | --- | --- | --- | --- |
| 42 | +0,19 | +0,70 | +0,77 | +0,55 |
| 43 | +0,26 | +0,70 | +0,81 | +0,59 |
| 44 | +0,26 | +0,70 | +0,85 | +0,60 |
| Promedio | +0,24 | +0,70 | +0,81 | +0,58 |

Diferencias de PSNR en dB, cuatro cuadros menos control de la misma semilla (Tabla E2 del informe).

La media de +0,582 dB supera el umbral con las tres escenas positivas, y según el criterio la ventaja se mantiene.

Aplicada a posteriori a las tres diferencias por escena, la prueba _t_ pareada bilateral da +0,58 dB de PSNR, con un intervalo de confianza al 95 % de -0,17 a +1,34 dB (p = 0,080), y +0,0065 de SSIM, de -0,0007 a +0,0137 (p = 0,061). Ambas son inconcluyentes según el criterio de tres vías, de modo que declarar comprometida la v1 cambia la jerarquía de la evidencia, pero no el veredicto sobre H1 (Sección 7.3.2). El intervalo de PSNR incluye el cero y valores muy superiores a 0,25 dB, la convención ilustrativa de mejora mínima relevante con que el informe lee los intervalos a posteriori (Sección 7.1.4).

La desviación estándar entre semillas (0,028 dB) es mucho menor que la de las medias de las tres escenas (0,30 dB), así que en esta configuración la incertidumbre proviene sobre todo del número de escenas. La fusión supera al control de su semilla en PSNR y en SSIM en las nueve combinaciones de escena y semilla. Ningún modelo de cuatro cuadros queda bajo la referencia bicúbica en las imágenes de entrenamiento, mientras que en evaluación los controles quedan a su nivel (de -0,06 a +0,07 dB).

## Comprobaciones

En cada _notebook_ de cuatro cuadros, el par de modelos de la v3 evaluado con el mismo código reproduce las Tablas 19 a 21. En cada _notebook_ de un cuadro, el control de la v3 reproduce su evaluación sobre las 500 imágenes de entrenamiento, con un PSNR medio de 38,59 dB (0,11 dB bajo la bicúbica, a la que supera en el 55,6 % de las posiciones).

La salida guardada de los _notebooks_ de cuatro cuadros (`TT2_MF_CONROT_S42` a `S44`) aún imprime la numeración anterior de tablas (`Tablas 20 a 22`) en lugar de `Tablas 19 a 21`, mientras que el código ya usa la numeración final del informe.

Los modelos de esta serie son también la referencia de los controles a posteriori con cuatro copias del cuadro 1 (`../copias`) y con degradación sintética (`../degradacion`), y los reevalúan la recaptura y las vistas adicionales de `3_evaluacion/`.

## Ubicación de las salidas en el repositorio

- _Checkpoints_ (mejor época y último estado): `2_entrenamiento/checkpoints/con_rotacion/`.
- Historiales por época: `2_entrenamiento/historial/con_rotacion/`.
- Resúmenes JSON individuales y `resumenes_unidos_con_rot.json`: `3_evaluacion/resultados/con_rotacion/resultados/` y `3_evaluacion/resultados/con_rotacion/`.
- Reconstrucciones de las escenas de evaluación (incluida `region08_pares_conrot_v3.png`): subcarpetas `Resultados_*` dentro de `3_evaluacion/resultados/con_rotacion/`.
