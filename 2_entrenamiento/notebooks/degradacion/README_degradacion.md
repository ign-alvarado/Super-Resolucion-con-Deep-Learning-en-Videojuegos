# Control entrenado con degradación sintética

Los notebooks `TT2_SF_DEGRADACION_S42`, `_S43` y `_S44` entrenan el **control de un cuadro** con entradas sintéticas en lugar de capturas reales.

Las entradas se obtienen del ground truth de 1080p con este proceso:

1. filtro gaussiano de σ = 0,5 px;
2. promedio de bloques de 2×2;
3. cuantización a 8 bits.

Ponen a prueba la hipótesis de que el control rinde como la interpolación bicúbica por el modelo de degradación de la entrada, y no por la red. Es un análisis a posteriori, pedido en la revisión del borrador (comentario #37).

## Configuración y criterio

- Usa la misma configuración y las mismas semillas (42 a 44) que el análisis con rotación (`../con_rotacion`).
- La evaluación se hace en dos condiciones:
  - **(a)** escenas de evaluación degradadas de la misma forma, frente a la bicúbica de esas mismas entradas;
  - **(b)** capturas reales de 540p.
- **Criterio fijado antes de ejecutar:** la hipótesis queda respaldada si en (a) el control sintético supera a la bicúbica sintética por +0,10 dB o más, en promedio y en las tres escenas, mientras que el control con capturas reales no supera a la bicúbica real.

## Archivos

| Carpeta | Contenido |
|---|---|
| `2_entrenamiento/notebooks/degradacion/` | Los tres notebooks |
| `2_entrenamiento/checkpoints/degradacion/` | `checkpoint_espcn_1frame_degr_sNN.pt` y `ultimo_estado_espcn_1frame_degr_sNN.pt` |
| `2_entrenamiento/historial/degradacion/` | `historial_1frame_degr_sNN.csv` |
| `3_evaluacion/resultados/degradacion/` | `degr_sNN_resumen.json` |

## Resultado

**Hipótesis respaldada.** Con entradas sintéticas, el control supera a la bicúbica por +0,82 dB en promedio, en las tres escenas y con las tres semillas. Cada control supera a la interpolación solo con el tipo de entrada con que se entrenó.

## Ejecución

En Google Colab con GPU, con `dataset.zip` en Drive. Las rutas están en la primera celda.
