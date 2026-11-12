# Control de cuatro copias del cuadro 1

Los notebooks `TT2_MF_COPIAS_S42`, `_S43` y `_S44` entrenan la red de **12 canales**, con la misma arquitectura que la variante de cuatro cuadros, pero con **cuatro copias del cuadro 1** como entrada.

Sirve para separar el aporte de los parámetros adicionales de la primera capa (un 54 % más que el control) del de la información sub-píxel. Es un análisis a posteriori, pedido en la revisión del borrador (comentario #35).

## Configuración

- Igual que la del análisis con rotación (`../con_rotacion`): mismo aumento de datos, con la misma transformación para las cuatro copias, precarga en GPU y semillas 42, 43 y 44.
- Se evalúa junto al control y a la variante de cuatro cuadros de la misma semilla.

**Criterio fijado antes de ejecutar:** con D_fus = cuatro cuadros − control y D_cop = copias − control, se calcula R = media de D_cop / media de D_fus. La lectura es:

- R < 0,25: los parámetros adicionales explican poco;
- 0,25 a 0,75: explican una parte;
- R > 0,75: explican la mayor parte.

## Archivos

| Carpeta | Contenido |
|---|---|
| `2_entrenamiento/notebooks/copias/` | Los tres notebooks |
| `2_entrenamiento/checkpoints/copias/` | `checkpoint_espcn_copias_sNN.pt` (mejor época) y `ultimo_estado_espcn_copias_sNN.pt` (estado para reanudar) |
| `2_entrenamiento/historial/copias/` | `historial_copias_sNN.csv`, con las métricas por época |
| `3_evaluacion/resultados/copias/` | `copias_sNN_resumen.json`, con la evaluación de cada semilla |

## Resultado

R = −1,01. En promedio, las copias quedaron 0,59 dB bajo el control (0,13 dB sin la semilla 44, que no convergió), frente a una ventaja de la fusión de +0,58 dB. Los parámetros adicionales no explican la ventaja, que proviene de la información sub-píxel.

## Ejecución

En Google Colab con GPU, con `dataset.zip` en Drive. Las rutas están en la primera celda.
