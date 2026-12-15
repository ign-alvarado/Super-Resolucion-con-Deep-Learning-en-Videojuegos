# Vistas adicionales de las escenas de evaluación: sensibilidad al encuadre

`TT2_VISTAS_ADICIONALES.ipynb` mide cuánto depende la ventaja de la fusión del encuadre de cada escena de evaluación (Anexo E.14 del informe del trabajo de título). Usa dos vistas nuevas por escena, capturadas con el _script_ de captura corregido, que espera el fin del render antes de leer cada cuadro. Sobre ellas evalúa sin reentrenar los 14 modelos ya entrenados (v1 a v4 y la serie con rotación con las semillas 42 a 44), la bicúbica y el TAA.

Es un análisis a posteriori y descriptivo, que no cambia la evaluación preespecificada ni la clasificación de H1 (la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro). La unidad estadística sigue siendo la escena (n = 3), porque las vistas de una misma escena no son observaciones independientes.

## Cómo se obtuvieron las vistas

Se capturaron con el `camera_3d.gd` corregido, con Vulkan en una GPU GTX 1050, y se procesaron con `procesar_resoluciones.py`. El _notebook_ se ejecutó en Colab con PyTorch 2.14.1 compilado para CUDA 13.0 (Tabla D2 del informe). Las reglas de ubicación se aplicaron antes de evaluar cualquier modelo, y ninguna vista se descartó después de capturarla:

| Escena | Regla |
|---|---|
| 01 | Cúpula original con `num_positions = 2`, usando las dos posiciones |
| 02 | Una posición por captura, girando el ángulo horizontal +45° y +90° desde la vista original, porque con dos posiciones la espiral encuadraba fuera de la hilera de objetos |
| 03 | Cúpula centrada en el punto medio de las cajas y esferas, con un radio un poco mayor y `num_positions = 2`, porque con el original se encuadraba solo el suelo |

Todas las imágenes capturadas están en `capturas/Evaluacion/0N/Cupula1/`: los cuatro cuadros de 540p, el _ground truth_ de 2160p, el TAA de 540p y sus versiones a 1080p, con nombres `extra_eval_escenaN_posicion_K_*.png`.

## Criterios (fijados antes de ejecutar)

- Una vista nueva con ráfaga defectuosa se informa, pero queda fuera de las lecturas (mismo control que la recaptura).
- La dirección frente al encuadre "se mantiene" si la ventaja de la fusión, promediada sobre las tres semillas de la serie con rotación, es positiva en todas las vistas válidas.
- El peso del encuadre se lee comparando la desviación estándar entre vistas de una misma escena con la desviación estándar entre las medias de las escenas.
- El contraste promediando las vistas de cada escena es una prueba _t_ pareada con n = 3, descriptiva.

Las lecturas se calculan sobre un conjunto principal (B), que toma la vista original de la escena 01 de su recaptura corregida, y sobre un conjunto de referencia (A), con las tres vistas originales del _dataset_.

## Resultados (conjunto principal)

| Lectura | Resultado |
|---|---|
| Ráfagas | La vista nueva 2 de la escena 02 se excluye por un par duplicado (2-4, el de menor desplazamiento esperado). Su contenido liso dificulta el registro, por lo que no puede afirmarse que tenga el defecto de captura, e incluida tendría la mayor ventaja de todas las vistas (+1,23 dB) |
| Dirección | Se mantiene, con ventaja positiva en las 8 vistas válidas, en PSNR y SSIM, y en las 7 ejecuciones |
| Peso del encuadre | Pesa tanto o más que la escena (0,155 frente a 0,056 dB) |
| Contraste promediando vistas | +0,65 dB de PSNR, IC 95 % [+0,51; +0,79], mientras que el intervalo de SSIM incluye el cero (descriptivo) |
| Escena 01 | Su ventaja va de +0,41 a +0,85 dB según la vista, así que su menor ventaja en la evaluación original depende del encuadre |

Las vistas promediadas acercan las tres escenas (+0,59, +0,70 y +0,66 dB) y estrechan el intervalo, pero no aumentan el número de escenas. Como el contraste es a posteriori y usa vistas ubicadas tras conocer la original, no puede leerse como un contraste de H1. Frente a los comparadores, el control queda entre -0,24 y +0,09 dB de la bicúbica en las ocho vistas válidas, y la variante de cuatro cuadros supera al TAA en cinco de ellas.

## Archivos

| Archivo | Contenido |
|---|---|
| `TT2_VISTAS_ADICIONALES.ipynb` | _Notebook_ (Colab con GPU; 5 a 10 minutos) |
| `resultados/rafagas_vistas.csv` | Control de la ráfaga de cada vista |
| `resultados/metricas_vistas.csv` | PSNR, SSIM y MAE de cada modelo, la bicúbica y el TAA en cada vista |
| `resultados/ventaja_por_vista.csv` | Ventaja de la fusión por vista y ejecución |
| `resultados/contrastes_vistas.csv` | Lecturas y contrastes de los conjuntos B (principal) y A (referencia) |
| `resultados/resumen_vistas.json` | Resumen |
| `resultados/mosaico_vistas.png` | Mosaico de las nueve vistas (Ilustración E1) |
| `capturas/` | Las 48 imágenes capturadas (16 por escena) |

La salida guardada del _notebook_ aún imprime la numeración anterior de tablas (`Tablas 20 a 22`) en lugar de `Tablas 19 a 21`, mientras que el código ya usa la numeración final del informe.
