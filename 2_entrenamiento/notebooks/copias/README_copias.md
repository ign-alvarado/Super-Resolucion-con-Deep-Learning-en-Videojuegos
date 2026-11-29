# Control con cuatro copias del cuadro 1

Los _notebooks_ `TT2_MF_COPIAS_S42`, `_S43` y `_S44` entrenan la red de **12 canales**, con la misma arquitectura que la variante de cuatro cuadros, pero con **cuatro copias del cuadro 1** como entrada.

Las variantes difieren por diseño en los canales de entrada y, por ello, en los parámetros, 41.196 en la de cuatro cuadros frente a 26.796 en el control (un 54 % más, todos en la primera capa). Este control separa el aporte de esos parámetros del de la información sub-píxel. Es un análisis a posteriori que no modifica la clasificación de H1 (Sección 7.5.2 y Anexo E.12 del informe del trabajo de título). H1 es la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro.

## Configuración

- La de la serie con rotación (`../con_rotacion`), que entrena ambas variantes con tres semillas y el aumento de datos planificado, con el mismo aumento de datos, la misma transformación para las cuatro copias, precarga en GPU y semillas 42, 43 y 44.
- El entorno de Colab difiere de esa serie, porque usa PyTorch 2.14.1 compilado para CUDA 13.0, frente a 2.11.0 (Tabla D2 del informe).
- Cada modelo se evalúa junto al control y a la variante de cuatro cuadros de la misma semilla.

## Criterio fijado antes de ejecutar

Con D_fus, la diferencia de PSNR entre la variante de cuatro cuadros y el control, y D_cop, la diferencia entre la red de copias y el control, ambas promediadas sobre las semillas por escena, se calcula R = media de D_cop / media de D_fus. La lectura es:

- R < 0,25: los parámetros adicionales explican poco;
- 0,25 a 0,75: explican una parte;
- R > 0,75: explican la mayor parte.

## Archivos

| Carpeta | Contenido |
|---|---|
| `2_entrenamiento/notebooks/copias/` | Los tres _notebooks_ |
| `2_entrenamiento/checkpoints/copias/` | `checkpoint_espcn_copias_sNN.pt` (mejor época) y `ultimo_estado_espcn_copias_sNN.pt` (estado para reanudar) |
| `2_entrenamiento/historial/copias/` | `historial_copias_sNN.csv`, con las métricas por época |
| `3_evaluacion/resultados/copias/` | `copias_sNN_resumen.json`, con la evaluación de cada semilla |

## Resultado

R = -1,01, de modo que según el criterio los parámetros adicionales no explican la ventaja de la fusión. Con cuatro copias del mismo cuadro, la red de doce canales quedó en promedio 0,59 dB bajo el control, frente a una ventaja de la fusión de +0,58 dB, y quedó bajo él en todas las escenas y semillas. El resultado respalda que la ventaja provenga de la información sub-píxel.

La semilla 44 alcanzó su mejor época en la 12, frente a la 33 y la 21 de las otras dos, y quedó 1,43 dB bajo la bicúbica. Sin ella, en una lectura descriptiva y no preespecificada, las copias quedan 0,13 dB bajo el control, R es de -0,22 y la conclusión es la misma. Las diferencias D_fus coinciden exactamente con las de esa serie, lo que confirma que la evaluación usó los mismos modelos.

## Ejecución

En Google Colab con GPU, con `dataset.zip` en Drive. Las rutas están en la primera celda.
