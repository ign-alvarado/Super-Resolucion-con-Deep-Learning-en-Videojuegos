# Evaluación en las ocho orientaciones del aumento de datos

`TT2_ORIENTACIONES.ipynb` evalúa los modelos de v1 a v4 con la entrada en cada una de las ocho orientaciones que ve la red durante el entrenamiento. Es un análisis a posteriori y descriptivo, de solo inferencia y ajeno al contraste de H1 (Sección 7.5.4 y Anexo E.7 del informe del trabajo de título). H1 es la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro.

## Método

Cada modelo de v1 a v4, en ambas variantes, reconstruye las tres escenas de evaluación con la entrada transformada por cada una de las ocho orientaciones del aumento de datos (con y sin espejado, por rotación de 0, 90, 180 o 270 grados). La salida se devuelve a la orientación original y se compara con el _ground truth_. Con la orientación identidad, el _notebook_ reproduce las métricas publicadas de las tres escenas y de las regiones 08 y 09 (Tablas 19 a 21, C8 y C9 del informe).

Pone a prueba uno de los mecanismos propuestos para el sangrado de color que la variante de cuatro cuadros muestra en los bordes entre colores saturados de la escena 03 (región 08). Según esa hipótesis, como el aumento de datos presenta el patrón de _jitter_ en ocho orientaciones, la red combinaría las cuatro muestras sin asociarlas a una posición sub-píxel fija.

## Salidas

Carpeta `resultados/`:

| Archivo | Contenido |
| --- | --- |
| `orientaciones_resultados.csv` | Métricas por modelo, orientación y escena |
| `psnr_medio_por_orientacion.csv` | PSNR medio por orientación |
| `ventaja_por_orientacion.csv` | Ventaja de la fusión por orientación |
| `escena03_rango_orientaciones.csv` | Mínimos y máximos por modelo en la escena 03 |
| `region08_orientaciones_v1.png` | Recortes de la región 08 |

## Resultado

En las ocho orientaciones, el PSNR medio de cada modelo varía 0,07 dB o menos y la ventaja de la fusión, 0,09 dB o menos, muy por debajo de la propia ventaja (+0,42 a +0,73 dB).

## Limitaciones

La prueba es débil, porque la invarianza concuerda con la hipótesis sin confirmarla. Una red que girara junto con la entrada la asociación de cada cuadro a su posición también daría el mismo resultado. Los valores de franja de borde e interior de este _notebook_ usan una calibración distinta de la del _notebook_ de verificación y solo sirven para comparar orientaciones entre sí. El ancho de la transición se mide en píxeles enteros y no distingue variantes.

Junto con el entrenamiento sin rotación (`2_entrenamiento/notebooks/sin_rotacion`), en el que el sobreimpulso de la fusión no baja y su MAE en la región 08 sigue siendo mayor que el del control, la hipótesis del sangrado no recibe apoyo y su origen sigue abierto (Anexo E.7).
