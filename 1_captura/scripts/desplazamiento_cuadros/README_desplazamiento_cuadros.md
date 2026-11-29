# Fidelidad de los cuadros de la ráfaga

`TT2_DESPLAZAMIENTO_CUADROS.ipynb` mide el PSNR de cada cuadro de la ráfaga, ampliado de 540p a 1080p por interpolación bicúbica, frente al _ground truth_ de su posición. Comprueba así la elección del cuadro 1 como entrada del modelo de control, la ESPCN que recibe un solo cuadro (Sección 5.6.3 y Tabla 11 del informe del trabajo de título).

El cuadro 1 se eligió antes del primer entrenamiento, por ser el de menor desplazamiento respecto de la grilla del _ground truth_. Este análisis es descriptivo, se hizo después de evaluar la ejecución principal (v1) y no intervino en el diseño ni en el entrenamiento.

## Método

- Amplía cada uno de los cuatro cuadros a 1080p con la interpolación bicúbica de Pillow, la misma de la referencia bicúbica de la evaluación.
- Compara cada cuadro ampliado con la copia a 1080p del _ground truth_ con PSNR, SSIM y MAE de torchmetrics, con la configuración de la evaluación de los modelos.
- Estima además el desplazamiento entre el cuadro ampliado y el _ground truth_ por correlación de fase sub-píxel, para compararlo con la norma esperada según la secuencia de Halton.
- Lo hace primero en las 3 escenas de evaluación y después en las 500 posiciones de entrenamiento.
- Informa los promedios por cuadro y el porcentaje de posiciones en que cada cuadro tiene el mayor PSNR.

## Archivos

| Archivo | Contenido |
|---|---|
| `TT2_DESPLAZAMIENTO_CUADROS.ipynb` | _Notebook_ del análisis |
| `desplazamiento_cuadros.csv` | Una fila por posición y cuadro, con `conjunto`, `escena`, `posicion`, `cuadro`, `psnr`, `ssim`, `mae` y el desplazamiento estimado (`desp_y`, `desp_x` y `desp_norma`, en píxeles de 1080p) |

## Resultado

| Cuadro | Desplazamiento esperado (px de 1080p) | PSNR en entrenamiento (dB) | Posiciones de entrenamiento en que es el más fiel | PSNR en evaluación (dB) |
| --- | --- | --- | --- | --- |
| 1 | 0,333 | 38,70 | 68,8 % | 33,26 |
| 2 | 0,601 | 38,25 | 18,6 % | 32,92 |
| 3 | 0,925 | 37,03 | 9,8 % | 32,01 |
| 4 | 0,758 | 37,74 | 2,8 % | 32,42 |

En promedio, el cuadro 1 es la entrada individual más fiel y supera en 0,96 dB en entrenamiento y en 0,84 dB en evaluación al cuadro 4, que el diseño experimental planificado preveía como entrada del control. Esa diferencia es del orden de la ventaja que el experimento busca medir. El orden de fidelidad es el inverso del de los desplazamientos, con una excepción en la escena de evaluación 01, la única con el defecto de captura, donde el cuadro con mayor PSNR es el 2 (28,01 frente a 27,79 dB del cuadro 1).

El desplazamiento estimado sobre imágenes con aliasing es solo aproximado, y el informe no lo usa. La razón entre el desplazamiento medido y el nominal que informa el trabajo proviene de la verificación del sentido del _jitter_ (`../eje_y_jitter`).

## Ejecución

Se ejecuta en Google Colab con GPU, que acelera el cálculo de las métricas con torchmetrics, y requiere `dataset.zip` en `MyDrive/TT2/Capturas Godot TT/`. El _notebook_ instala torchmetrics, copia y descomprime el _dataset_ en el disco de la sesión, precarga las imágenes en RAM y guarda `desplazamiento_cuadros.csv` en `MyDrive/TT2/`. Las 500 posiciones de entrenamiento tardaron unos 24 minutos, y la variable `N_TRAIN` permite procesar una muestra menor.
