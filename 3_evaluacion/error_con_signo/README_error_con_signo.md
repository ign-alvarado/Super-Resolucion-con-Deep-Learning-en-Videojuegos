# Error medio con signo por canal

`TT2_ERROR_CON_SIGNO.ipynb` descompone el error cuadrático medio de cada canal en **sesgo² + varianza**, para distinguir si un error se debe a un desplazamiento sistemático de intensidad o de color o a un error disperso (Sección 7.8 y Anexo E.11 del informe del trabajo de título).

Es un análisis a posteriori que no modifica la clasificación de H1 (la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro). Comprueba si el error de las redes en el cielo de la región 03, varios decibeles bajo la interpolación, proviene de un sesgo sistemático, y si las redes presentan un sesgo que afecte al contraste de H1.

## Método

- **Qué se descompone:** las tres escenas de evaluación completas y las nueve regiones de interés.
- **Qué se evalúa:** 14 modelos (v1 a v4 y la serie con rotación con las semillas 42 a 44), la interpolación bicúbica y el TAA.
- **Cómo:** en punto flotante y en niveles de 0 a 255.
- **Prueba diagnóstica:** se estima el sesgo por canal de cada modelo en las 500 imágenes de entrenamiento, se resta de sus reconstrucciones de evaluación y se recalcula el PSNR.

**Criterio fijado antes de ejecutar:**

- **Sesgo relevante:** el sesgo de algún canal en una escena completa es de 0,5 niveles o más y explica al menos el 10 % del ECM de la región 03.
- **El sesgo explica la caída del cielo:** la corrección recupera al menos la mitad de la distancia en PSNR a la bicúbica en la región 03.

## Archivos

| Archivo | Contenido |
|---|---|
| `TT2_ERROR_CON_SIGNO.ipynb` | _Notebook_ (Colab con GPU) |
| `resultados/sesgo_por_canal.csv` | Sesgo, varianza y ECM por modelo, escena o región y canal |
| `resultados/correccion_diagnostica.csv` | PSNR antes y después de restar el sesgo de entrenamiento |
| `resultados/resumen_sesgo.json` | Resumen y lectura de los criterios |

## Resultado

Según el criterio, el sesgo es relevante en los 14 modelos, pero no explica la caída del cielo en ninguno, porque la corrección cambia el PSNR de la región 03 en 0,00 dB de promedio.

- **El sesgo de escena no viene de las redes.** El criterio se activa por la escena 01, cuyo sesgo de unos 0,6 niveles comparten la bicúbica y el TAA, que no aprenden. A nivel de escena explica a lo sumo el 1,4 % del ECM de cualquier modelo, así que no explica que el control rinda al nivel de la bicúbica ni afecta a la conclusión sobre H1.
- **En el cielo (región 03), las redes sí tienen un sesgo propio.** Lo oscurecen en unos 0,6 niveles, lo que explica entre el 81 % y el 84 % de su error ahí, frente al 30 % de los comparadores. Restar el sesgo medido en entrenamiento no lo corrige, de modo que no es un desplazamiento global del modelo, sino un sesgo que depende del contenido y aparece en zonas planas y claras.
- **En las caras saturadas (regiones 08 y 09),** la variante de cuatro cuadros desplaza el color hasta 2,1 niveles en un canal, un sesgo que explica entre el 12 % y el 21 % de su error. Promediado sobre la región, es menor que los 3 a 6 niveles que mide el _notebook_ de verificación en el interior de cada cara (Anexo E.5).

## Ejecución

En Google Colab con GPU, con `dataset.zip` y los _checkpoints_ en Drive. Las rutas están en la primera celda.
