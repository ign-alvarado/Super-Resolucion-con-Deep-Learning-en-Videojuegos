# Desplazamiento entre pares de cuadros

`TT2_DESPLAZAMIENTO_PARES.ipynb` comprueba si las cuatro capturas de cada ráfaga tienen el desplazamiento sub-píxel de Halton(2,3) que fija el protocolo. Lo mide cuadro contra cuadro, sin pasar por el _ground truth_ (Anexo E.9 del informe del trabajo de título).

Es un análisis a posteriori, que no modifica la clasificación de H1 (la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro).

## Método

- Registra los 6 pares de cuadros de cada ráfaga por correlación de fase sub-píxel (`skimage.registration.phase_cross_correlation`, con sobremuestreo de 100, una precisión de 0,01 píxeles), sobre la luminancia a 540p y con ventana de Hann.
- Compara el desplazamiento medido con el esperado, escalado por una ganancia global _g_ estimada en entrenamiento.
- Calcula el MAE entre los cuadros de cada par antes y después de alinearlos.
- Resume cada ráfaga en su error mediano de par y su coseno medio de dirección.
- Lo hace en las 500 posiciones de entrenamiento y en las 3 de evaluación.

Según el criterio fijado antes de ejecutar, una escena de evaluación es anómala si su error mediano de par supera el percentil 95 de entrenamiento o si su coseno medio de dirección queda bajo el percentil 5.

## Archivos

| Archivo | Contenido |
|---|---|
| `TT2_DESPLAZAMIENTO_PARES.ipynb` | _Notebook_ (Colab, sin GPU; unos 10 a 15 minutos) |
| `pares_entrenamiento.csv` | Una fila por par y por posición de entrenamiento, con el desplazamiento medido y el esperado y el MAE sin alinear y alineado |
| `pares_evaluacion.csv` | Lo mismo para las 3 escenas de evaluación |
| `resumen_pares.json` | Ganancia, umbrales y clasificación de cada escena de evaluación |
| `posiciones_con_defecto.py` | _Script_ en la misma carpeta que, a partir de `pares_entrenamiento.csv` y `pares_evaluacion.csv`, genera `dataset/posiciones_con_defecto_de_captura.csv` |
| `README_posiciones_con_defecto.md` | Documentación en la misma carpeta sobre `posiciones_con_defecto.py` y `dataset/posiciones_con_defecto_de_captura.csv` |

## Resultado

Con el criterio preespecificado, ninguna escena de evaluación resulta anómala (_g_ = 0,664), porque su referencia de entrenamiento incluía posiciones afectadas por el mismo defecto y el criterio no discrimina.

Descriptivamente, la escena de evaluación 01 y 57 de las 500 posiciones de entrenamiento (11,4 %), concentradas en las escenas 02, 03 y 06, tienen los cuadros 2 y 3 casi duplicados. Con una referencia restringida a las siete escenas de entrenamiento que siguen el patrón esperado, elegida después de ver los resultados (_g_ = 0,915), la escena de evaluación 01 queda fuera de lo esperable y las escenas de evaluación 02 y 03 siguen dentro.

El defecto actúa en contra de la variante de cuatro cuadros, que recibe menos información sub-píxel de la prevista. Una recaptura confirmó después su causa, la lectura del _viewport_ antes de que terminara el render (`3_evaluacion/recaptura`).

`pares_entrenamiento.csv` es además la referencia que usa `TT2_RECAPTURA_EVALUACION.ipynb`, restringida a las escenas 01, 04, 05, 07, 08, 09 y 10.

## Ejecución

Se ejecuta en Google Colab, con `dataset.zip` en Drive, y la ruta está en la primera celda.
