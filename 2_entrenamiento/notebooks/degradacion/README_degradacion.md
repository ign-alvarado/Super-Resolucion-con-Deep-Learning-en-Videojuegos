# Control entrenado con degradación sintética

Los _notebooks_ `TT2_SF_DEGRADACION_S42`, `_S43` y `_S44` entrenan el control de un cuadro con entradas sintéticas en lugar de capturas reales. Ponen a prueba la hipótesis de que el control rinde como la interpolación bicúbica por el modelo de degradación de la entrada y no por la red. Es un análisis a posteriori que no modifica la clasificación de H1 (Secciones 7.5.2 y 7.7.2 y Anexo E.13 del informe del trabajo de título). H1 es la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro.

Las entradas se obtienen del _ground truth_ de 1080p con este proceso:

1. filtro gaussiano de σ = 0,5 px, el valor de la regla (factor - 1)/2 de scikit-image, porque Shi et al. (2016, Sec. 2) no informan el suyo;
2. promedio de bloques de 2×2;
3. cuantización a 8 bits.

## Configuración y criterio

- Usa la configuración y las semillas (42 a 44) de la serie con rotación (`../con_rotacion`), que entrena ambas variantes con el aumento de datos planificado.
- Se ejecutó en Colab con PyTorch 2.14.1 compilado para CUDA 13.0, frente a 2.11.0 en esa serie (Tabla D2 del informe).
- La evaluación se hace en dos condiciones:
  - (a) escenas de evaluación degradadas con el mismo proceso, frente a la bicúbica de esas mismas entradas;
  - (b) capturas reales de 540p.
- En ambas se incluye como referencia el control con capturas reales de la misma semilla.
- Según el criterio fijado antes de ejecutar, la hipótesis queda respaldada si en (a) el control sintético supera a la bicúbica sintética por +0,10 dB o más, en promedio y en las tres escenas, mientras que el control con capturas reales no supera a la bicúbica real.

## Archivos

| Carpeta | Contenido |
|---|---|
| `2_entrenamiento/notebooks/degradacion/` | Los tres _notebooks_ |
| `2_entrenamiento/checkpoints/degradacion/` | `checkpoint_espcn_1frame_degr_sNN.pt` y `ultimo_estado_espcn_1frame_degr_sNN.pt` |
| `2_entrenamiento/historial/degradacion/` | `historial_1frame_degr_sNN.csv` |
| `3_evaluacion/resultados/degradacion/` | `degr_sNN_resumen.json` |

## Resultado

Según el criterio, la hipótesis queda respaldada.

| Comparación | Media de las tres escenas (dB) |
| --- | --- |
| Control sintético menos bicúbica sintética | +0,82 |
| Control real menos bicúbica real | +0,03 |
| Control sintético aplicado a capturas reales menos bicúbica real | -1,29 |
| Control real aplicado a entradas sintéticas menos bicúbica sintética | -0,58 |

Con entradas sintéticas, el control supera a la bicúbica en las tres escenas y con las tres semillas. Cada control supera a la interpolación solo con el tipo de entrada con que se entrenó y queda por debajo con el otro. Esa doble disociación descarta que la arquitectura de tres capas, el volumen de datos o la duración del entrenamiento impidan por sí mismos superar a la interpolación (Tabla E14 del informe).

## Ejecución

Se ejecutan en Google Colab con GPU, con `dataset.zip` en Drive, y las rutas están en la primera celda.
