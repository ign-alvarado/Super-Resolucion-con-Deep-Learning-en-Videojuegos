# Vistas adicionales de las escenas de evaluación: sensibilidad al encuadre

`TT2_VISTAS_ADICIONALES.ipynb` mide cuánto depende la ventaja de la fusión del encuadre de cada escena de evaluación (Anexo E.14). Usa dos vistas nuevas por escena, capturadas con el sistema corregido, y evalúa los 14 modelos ya entrenados (v1 a v4 y semillas 42 a 44 con rotación) sin reentrenar.

Es un análisis a posteriori y descriptivo. No cambia la evaluación preespecificada ni la clasificación de H1. La unidad estadística sigue siendo la escena (n = 3), porque las vistas de una misma escena no son independientes.

## Cómo se obtuvieron las vistas

Se capturaron con `camera_3d.gd` con la espera corregida y se procesaron con `procesar_resoluciones.py`. Las reglas de ubicación se fijaron antes de evaluar cualquier modelo:

| Escena | Regla |
|---|---|
| 01 | Cúpula original con `num_positions = 2`; se usan las dos posiciones |
| 02 | Una posición por captura, girando el ángulo horizontal +45° y +90° desde la vista original |
| 03 | Cúpula centrada en el centro de los objetos, radio un poco mayor y `num_positions = 2` |

Todas las imágenes capturadas están en `capturas/Evaluacion/0N/Cupula1/`: los cuatro cuadros de 540p, el *ground truth* de 2160p, el TAA de 540p y sus versiones a 1080p, con nombres `extra_eval_escenaN_posicion_K_*.png`.

## Criterios (fijados antes de ejecutar)

- Una vista nueva con ráfaga defectuosa queda fuera de las lecturas (mismo control que la recaptura).
- **Dirección frente al encuadre:** «se mantiene» si la ventaja de la fusión de E.4 es positiva en todas las vistas válidas.
- **Peso del encuadre:** se compara la desviación estándar entre vistas de una misma escena con la desviación estándar entre las medias de las escenas.
- **Contraste promediando las vistas de cada escena:** *t* pareado con n = 3, descriptivo.

## Resultados (conjunto principal)

| Lectura | Resultado |
|---|---|
| Ráfagas | La vista nueva 2 de la escena 02 se excluye por par duplicado; las demás son correctas |
| Dirección | **Se mantiene:** ventaja positiva en las 8 vistas válidas, en PSNR y SSIM, y en las 7 ejecuciones |
| Peso del encuadre | **Pesa tanto o más que la escena:** 0,155 frente a 0,056 dB |
| Contraste promediando vistas | +0,65 dB, IC 95 % [+0,51; +0,79] (descriptivo) |
| Escena 01 | Su ventaja va de +0,41 a +0,85 dB según la vista, así que su menor ventaja en la evaluación original depende del encuadre |

## Archivos

| Archivo | Contenido |
|---|---|
| `TT2_VISTAS_ADICIONALES.ipynb` | Notebook (Colab con GPU; 5 a 10 minutos) |
| `resultados/rafagas_vistas.csv` | Control de la ráfaga de cada vista |
| `resultados/metricas_vistas.csv` | PSNR, SSIM y MAE de cada modelo, la bicúbica y el TAA en cada vista |
| `resultados/ventaja_por_vista.csv` | Ventaja de la fusión por vista y ejecución |
| `resultados/contrastes_vistas.csv` | Lecturas y contrastes de los conjuntos B (principal) y A (referencia) |
| `resultados/resumen_vistas.json` | Resumen |
| `resultados/mosaico_vistas.png` | Mosaico de las nueve vistas (Ilustración E1) |
| `capturas/` | Las 48 imágenes capturadas (16 por escena) |
