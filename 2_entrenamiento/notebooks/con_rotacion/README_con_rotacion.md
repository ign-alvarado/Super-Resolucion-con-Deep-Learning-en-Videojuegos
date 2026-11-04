# Análisis de sensibilidad a la semilla con el aumento de datos planificado

Análisis a posteriori, descriptivo y ajeno al contraste de H1 (Secciones 7.5.3 y 8.5 y Anexo E.4 del informe). Mide cuánto cambia la diferencia entre variantes al repetir el entrenamiento con otra semilla, con el aumento de datos de v1 a v4.

**Configuración.** La de la v3 (10.000 muestras por época, paciencia 10, `ReduceLROnPlateau` con `mode='max'`), con el aumento de datos planificado: espejado horizontal al 50 % y rotación de 0, 90, 180 o 270 grados. Difiere de la v3 en el método de carga (RAM para el control y VRAM para la variante de cuatro cuadros, como la v4), en la semilla de entrenamiento separada de la de partición y en la compilación de PyTorch (2.11.0 compilado para CUDA 13.0, en Google Colab con Tesla T4). Por eso la semilla 42 de esta serie no reproduce la v3.

**Semillas.** Semilla de entrenamiento 42, 43 o 44 (inicialización, recortes, aumento y orden de los lotes). La partición entrenamiento/validación es la misma en las seis corridas, fijada con la semilla 42. Todos los archivos llevan el sufijo de su semilla (`_s42`, `_s43`, `_s44`).

**Orden de ejecución.** `TT2_SF_CONROT_S42`, `TT2_MF_CONROT_S42`, `TT2_SF_CONROT_S43`, `TT2_MF_CONROT_S43`, `TT2_SF_CONROT_S44`, `TT2_MF_CONROT_S44`. Cada notebook de cuatro cuadros usa el control de su misma semilla. Los de las semillas 42 y 43 muestran un agregado parcial; `TT2_MF_CONROT_S44` aplica el criterio con las tres semillas y guarda el `mf_conrot_semillas_resumen.json` definitivo.

**Criterio fijado antes de ejecutar** (encabezado de cada notebook). Para cada escena se promedia sobre las tres semillas la diferencia cuatro cuadros menos control de la misma semilla. La ventaja de la ejecución principal se mantiene si la media de las tres escenas es de +0,42 dB o más y positiva en las tres; se reduce si queda entre 0 y +0,42 dB; desaparece si es de 0 dB o menos.

**Resultado.** Diferencia media por semilla de +0,551, +0,592 y +0,604 dB (desviación estándar 0,028 dB). Promediada sobre las semillas: +0,237, +0,702 y +0,809 dB en las escenas 01, 02 y 03, con media de +0,582 dB; según el criterio, la ventaja se mantiene. Ningún modelo de cuatro cuadros queda bajo la referencia bicúbica sobre las imágenes de entrenamiento. Los controles quedan al nivel de la referencia bicúbica en evaluación (de -0,06 a +0,07 dB). La desviación estándar entre semillas (0,028 dB) es mucho menor que la de las medias de las tres escenas (0,30 dB), de modo que en esta configuración la incertidumbre proviene sobre todo del número de escenas. El resultado es descriptivo: con tres escenas, la prueba t sobre las medias por escena da p = 0,080, solo como referencia.

**Comprobaciones.** En cada notebook de cuatro cuadros, el par v3 evaluado con el mismo código reproduce las Tablas 20 a 22. En cada notebook de control, el control v3 reproduce el análisis sobre las 500 imágenes de entrenamiento (38,59 dB; -0,11 dB; 55,6 %).

**Ubicación de las salidas en el repositorio.**
- Checkpoints (mejor época y último estado): `2_entrenamiento/checkpoints/con_rotacion/`.
- Historiales por época: `2_entrenamiento/historial/con_rotacion/`.
- Resúmenes JSON y reconstrucciones de las escenas de evaluación (incluida `region08_pares_conrot_v3.png`): `3_evaluacion/resultados/con_rotacion/`.
