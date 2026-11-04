# TT2_CST_INF.ipynb

Mide el costo de inferencia de las dos arquitecturas del TT2, la ESPCN de 1 cuadro y la de 4 cuadros. Corresponde a la Sección 7.6 y la Tabla 38 del informe.

## Para qué sirve

La fusión de cuatro cuadros amplía la primera capa de la red, de 3 a 12 canales de entrada. Este _notebook_ mide cuánto encarece eso el procesamiento de un cuadro, de 540p a 1080p. Es un análisis complementario, ejecutado después del entrenamiento sin modificar ninguno de sus procesos.

## Requisitos

- Google Colab con un entorno de GPU (la medición del TT2 se hizo en una Tesla T4)
- Acceso a Google Drive con el _dataset_ comprimido (`dataset.zip`) y los _checkpoints_ de la v4

## Uso

Ejecute las celdas en orden, en una sesión nueva y sin entrenar en paralelo. Conecte el entorno de GPU antes de la celda de preparación del _dataset_, porque los datos locales no persisten si se cambia de tipo de entorno.

| Celda | Función |
| --- | --- |
| 1 | Verifica la GPU disponible |
| 2 | Monta Drive, copia y descomprime el _dataset_ |
| 3 | Instala las dependencias |
| 4 | Verifica el entorno y los archivos de evaluación |
| 5 | Define la arquitectura ESPCN |
| 6 | Carga los _checkpoints_ de la v4 y reproduce el PSNR de la escena 01 (27,63 y 28,04 dB), para confirmar que se miden los modelos evaluados |
| 7 | Mide el tiempo de inferencia: 3 rondas de 300 repeticiones, alternando el orden de las variantes |
| 8 | Imprime el resumen y guarda un CSV con fecha en Drive |

## Qué mide

- **Tiempo de la red:** una pasada completa de la red, con la entrada ya en la memoria de la GPU.
- **Tiempo de la red con copia:** incluye la transferencia de la entrada desde la memoria del sistema, que en la variante de 4 cuadros es cuatro veces mayor.
- **Número de parámetros y operaciones por cuadro:** en GMAC, miles de millones de multiplicaciones y acumulaciones.

El tiempo depende solo de la arquitectura, no de los pesos, así que el resultado es válido para las cuatro ejecuciones.

## Salida

`costo_inferencia_AAAAMMDD_HHMM.csv`, con la mediana y los percentiles 5 y 95 de cada ronda y variante. La medición reportada en el TT2 corresponde a `costo_inferencia_20260930_0033.csv`.

Resultado del TT2 (mediana de tres rondas): 11,12 ms con un cuadro y 14,04 ms con cuatro para la red sola (+26 %), y 12,12 y 17,66 ms con la copia de la entrada. Las operaciones por cuadro son 13,84 y 21,30 GMAC (+54 %).

## Limitaciones

Las cifras corresponden a una Tesla T4, con precisión de 32 bits, un cuadro por vez y sin optimizaciones de despliegue. Sirven para comparar las dos variantes entre sí, no para estimar tiempos en otro hardware ni para compararlas con soluciones comerciales. Los tiempos de Colab varían entre sesiones, y la medición del TT2 se realizó en una sola.
