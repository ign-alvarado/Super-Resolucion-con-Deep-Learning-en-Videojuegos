# Desplazamiento entre pares de cuadros

`TT2_DESPLAZAMIENTO_PARES.ipynb` comprueba si las cuatro capturas de cada ráfaga tienen el desplazamiento sub-píxel de Halton(2,3) que fija el protocolo. Lo mide **cuadro contra cuadro**, sin pasar por el ground truth.

Es un análisis a posteriori, pedido en la revisión del borrador (comentario #16).

## Método

- Registra los 6 pares de cuadros de cada ráfaga por correlación de fase sub-píxel (`skimage.registration.phase_cross_correlation`, con sobremuestreo de 100). Trabaja sobre la luminancia a 540p con ventana de Hann.
- Compara el desplazamiento medido con el esperado, escalado por una ganancia global *g*.
- Calcula el MAE entre cuadros antes y después de alinearlos.
- Lo hace en las 500 posiciones de entrenamiento y en las 3 de evaluación.
- **Criterio fijado antes de ejecutar:** una escena de evaluación es anómala si su error mediano de par supera el percentil 95 de entrenamiento, o si su coseno medio de dirección queda bajo el percentil 5.

## Archivos

| Archivo | Contenido |
|---|---|
| `TT2_DESPLAZAMIENTO_PARES.ipynb` | Notebook (Colab, sin GPU; unos 10 a 15 minutos) |
| `pares_entrenamiento.csv` | Una fila por par y por posición de entrenamiento: desplazamiento medido y esperado, y MAE sin alinear y alineado |
| `pares_evaluacion.csv` | Lo mismo para las 3 escenas de evaluación |
| `resumen_pares.json` | Ganancia, umbrales y clasificación de cada escena de evaluación |

## Resultado

- **Con el criterio preespecificado,** ninguna escena es anómala, porque la referencia de entrenamiento incluía posiciones afectadas.
- **Descriptivamente,** la escena de evaluación 01 y 57 de las 500 posiciones de entrenamiento (escenas 02, 03 y 06) tienen cuadros casi duplicados.
- La causa se confirmó después: la lectura del viewport se hacía antes de que terminara el render. Ver `3_evaluacion/recaptura`.

`pares_entrenamiento.csv` es además la referencia que usa `TT2_RECAPTURA_EVALUACION.ipynb`, restringida a las escenas 01, 04, 05, 07, 08, 09 y 10.

## Ejecución

En Google Colab, con `dataset.zip` en Drive. La ruta está en la primera celda.
