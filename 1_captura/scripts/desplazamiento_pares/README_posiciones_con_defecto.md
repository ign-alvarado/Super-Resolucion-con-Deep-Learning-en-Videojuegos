# Posiciones con el defecto de captura

`posiciones_con_defecto.py` lista las posiciones del _dataset_ cuyos cuadros 2 y 3 se capturaron casi sin el desplazamiento relativo esperado, por la lectura del _viewport_ antes de que terminara el render (Anexos E.9 y E.10 del informe). El _dataset_ publicado conserva esas posiciones sin corregir.

## Regla

Una posición se marca si la norma del desplazamiento medido en el par 2-3 es menor que 0,1 píxeles de 540p, cuando el esperado es de 0,747 píxeles. Los desplazamientos provienen del registro entre pares de `TT2_DESPLAZAMIENTO_PARES.ipynb`.

## Resultado

- 57 de las 500 posiciones de entrenamiento: 17 en la escena 02, 18 en la 03 y 22 en la 06, con una norma mediana del par 2-3 de 0,05 píxeles y un cociente mediano de MAE (par 2-3 frente a la media de los otros cinco pares) de 0,33, 0,44 y 0,41.
- La escena de evaluación 01.
- La posición 429 de la escena 09 también cumple la regla, pero es un caso aislado en una escena cuyas demás posiciones siguen el patrón esperado. Se informa marcada y fuera del recuento de 57, que se limitó a las escenas 02, 03 y 06 después de ver los datos.

## Archivos

| Archivo | Contenido |
|---|---|
| `posiciones_con_defecto.py` | _Script_ |
| `dataset/posiciones_con_defecto_de_captura.csv` | Una fila por posición marcada, con el desplazamiento medido del par 2-3, su norma, el cociente de MAE, si entra en el recuento de 57 y una observación |

## Ejecución

```
python posiciones_con_defecto.py --entrenamiento pares_entrenamiento.csv --evaluacion pares_evaluacion.csv --salida ../../../dataset/posiciones_con_defecto_de_captura.csv
```

Requiere `numpy` y `pandas`.
