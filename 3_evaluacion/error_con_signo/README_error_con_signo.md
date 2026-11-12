# Error medio con signo por canal

`TT2_ERROR_CON_SIGNO.ipynb` descompone el error cuadrático medio de cada canal en **sesgo² + varianza**. Así puede distinguir si un error se debe a un desplazamiento sistemático de intensidad o de color, o a un error disperso.

Es un análisis a posteriori, pedido en la revisión del borrador (comentarios #31, #33 y #38).

## Método

- **Qué se descompone:** las tres escenas de evaluación completas y las nueve regiones de interés.
- **Qué se evalúa:** 14 modelos (v1 a v4, y con rotación con las semillas 42 a 44), la interpolación bicúbica y el TAA.
- **Cómo:** en punto flotante y en niveles de 0 a 255.
- **Prueba diagnóstica:** se estima el sesgo por canal de cada modelo en las 500 imágenes de entrenamiento, se resta de sus reconstrucciones de evaluación y se recalcula el PSNR.

**Criterio fijado antes de ejecutar:**

- **Sesgo relevante:** el sesgo de algún canal en una escena completa es de 0,5 niveles o más y explica al menos el 10 % del ECM de la región 03.
- **El sesgo explica la caída del cielo:** la corrección recupera al menos la mitad de la distancia en PSNR a la bicúbica en la región 03.

## Archivos

| Archivo | Contenido |
|---|---|
| `TT2_ERROR_CON_SIGNO.ipynb` | Notebook (Colab con GPU) |
| `resultados/sesgo_por_canal.csv` | Sesgo, varianza y ECM por modelo, escena o región, y canal |
| `resultados/correccion_diagnostica.csv` | PSNR antes y después de restar el sesgo de entrenamiento |
| `resultados/resumen_sesgo.json` | Resumen y lectura de los criterios |

## Resultado

- **El sesgo de escena no viene de las redes.** El sesgo de unos 0,6 niveles de la escena 01 lo comparten la bicúbica y el TAA. A nivel de escena explica a lo sumo el 1,4 % del ECM.
- **En el cielo (región 03), las redes sí tienen un sesgo propio.** Lo oscurecen en unos 0,6 niveles, lo que explica entre el 81 % y el 84 % de su error ahí. La corrección diagnóstica no lo elimina.
- **En las caras saturadas (regiones 08 y 09),** la variante de cuatro cuadros desplaza el color hasta 2,1 niveles en un canal.

## Ejecución

En Google Colab con GPU, con `dataset.zip` y los checkpoints en Drive. Las rutas están en la primera celda.
