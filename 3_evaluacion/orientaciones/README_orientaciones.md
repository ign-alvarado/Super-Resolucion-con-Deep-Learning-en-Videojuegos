# Evaluación en las ocho orientaciones del aumento de datos

Notebook: `TT2_ORIENTACIONES.ipynb` (Google Colab, solo inferencia). Análisis a posteriori, descriptivo y ajeno al contraste de H1 (Sección 7.5.4 y Anexo E.7 del informe).

**Qué hace.** Cada modelo de v1 a v4 (ambas variantes) reconstruye las tres escenas de evaluación con la entrada transformada por cada una de las ocho orientaciones del aumento de datos (espejado sí o no, por rotación de 0, 90, 180 o 270 grados). La salida se devuelve a la orientación original y se compara con el ground truth. La orientación identidad reproduce las Tablas 20 a 22 y C8–C9.

**Salidas (carpeta `resultados/`).**
- `orientaciones_resultados.csv`: métricas por modelo, orientación y escena.
- `psnr_medio_por_orientacion.csv` y `ventaja_por_orientacion.csv`: PSNR medio y ventaja de la fusión por orientación.
- `escena03_rango_orientaciones.csv`: mínimos y máximos por modelo en la escena 03.
- `region08_orientaciones_v1.png`: recortes de la región 08.

**Resultado.** En las ocho orientaciones, el PSNR medio de cada modelo varía 0,07 dB o menos y la ventaja de la fusión varía 0,09 dB o menos, muy por debajo de la propia ventaja (+0,42 a +0,73 dB).

**Limitaciones.** Es una prueba débil: la invarianza concuerda con la hipótesis de la Sección 7.5.4 sin confirmarla. Los valores de franja de borde e interior de este notebook usan una calibración distinta de la del notebook de verificación y solo sirven para comparar orientaciones entre sí. El ancho de la transición se mide en píxeles enteros y no distingue variantes.
