# Verificación de resultados y análisis complementarios

`TT2_VERIFICACION.ipynb` comprueba que los modelos guardados reproducen los valores publicados en el informe y calcula cuatro análisis complementarios. No entrena ningún modelo ni modifica archivos existentes; solo escribe en una carpeta nueva de resultados.

## Qué verifica

| Tabla del informe | Qué se recalcula |
| --- | --- |
| Tablas 20, 21 y 22 | PSNR, SSIM y MAE de los ocho mejores checkpoints, del TAA y del bicúbico en las tres escenas de evaluación |
| Tabla 25 | Diferencia media, t(2), p bilateral y dz de los ocho contrastes de H1 |
| Tabla 26 | Intervalo de confianza al 95 % de la diferencia de PSNR y de SSIM |
| Tabla 11 | PSNR medio del bicúbico en entrenamiento (38,70 dB) y en evaluación (33,26 dB) |
| Tablas 35, 36, C8 y C9 | PSNR, SSIM y MAE de las regiones 08 y 09 de la escena 03, medidos sobre las reconstrucciones en 8 bits |

En el TT2, los 200 valores recalculados coinciden con los publicados, cinco de ellos con una diferencia de una unidad en el último decimal (Sección 7.10 del informe). Cada valor se marca `OK` si coincide con el informe al mismo número de decimales, `OK (±1)` si difiere en una unidad del último decimal y `DIFERENCIA` en otro caso. Las diferencias de una unidad son esperables entre ejecuciones en GPU o con otra versión de PyTorch. La última celda informa cuántos valores coinciden.

La verificación de las Tablas 20 a 22 confirma además que la entrada de 12 canales concatena los cuadros 1 a 4 en ese orden.

## Análisis complementarios

Son descriptivos y se hicieron después de conocer los resultados, de modo que no forman parte del contraste de H1. En el informe, el análisis A corresponde a la Sección 6.1.5; el B, a los Anexos E.5, E.6 y E.8; el C, a la Sección 7.3.2, y el D, al Anexo E.1.

- **A. Brecha entre validación y entrenamiento.** El PSNR de entrenamiento se calcula con la pérdida MSE media de cada época, como 10·log10(1 / pérdida). La brecha es el PSNR de validación menos el de entrenamiento en la mejor época de cada variante. Sirve para ver si la partición por muestra favorece más a una variante que a la otra. Las pérdidas de v1 y v2 están redondeadas a 4 decimales en la planilla, así que esas brechas son solo indicativas.
- **B. Regiones 08 y 09 de la escena 03.** Separa el error de cada modelo entre la banda de borde (a 3 px o menos de un borde del ground truth) y el interior (a 6 px o más). Calcula el sesgo de color con signo en el interior de cada cara, el porcentaje de píxeles de borde con sobreoscilación de más de 3 niveles y el error en luminancia frente a crominancia (YCbCr). También entrega el perfil del borde rojo-verde y el error por fase de PixelShuffle (fila y columna par o impar).
- **C. Último estado frente al mejor checkpoint.** Repite los contrastes de v3 y v4 con el último estado guardado en lugar del mejor checkpoint. Sirve para ver si elegir el checkpoint por el PSNR de validación cambia la conclusión.
- **D. Imágenes de entrenamiento.** Evalúa todos los modelos y el bicúbico sobre las 500 imágenes completas de entrenamiento. Informa el PSNR y el MAE medios, la diferencia con el bicúbico por escena y el porcentaje de posiciones en que cada modelo supera al bicúbico. Sirve para distinguir si el rendimiento del control al nivel del bicúbico aparece también en los datos de entrenamiento.

## Archivos necesarios en Google Drive

Todos van en `MyDrive/TT2/`, la carpeta donde los notebooks de entrenamiento guardan sus salidas por defecto:

```
MyDrive/TT2/
├── Capturas Godot TT/dataset.zip
├── metricas_entrenamiento.xlsx
├── checkpoint_espcn_1frame_v1.pt       checkpoint_espcn_4frame_v1.pt          
├── checkpoint_espcn_1frame_v2.pt       checkpoint_espcn_4frame_v2.pt
├── checkpoint_espcn_1frame_v3.pt       checkpoint_espcn_4frame_v3.pt
├── checkpoint_espcn_1frame_v4.pt       checkpoint_espcn_4frame_v4.pt
├── ultimo_estado_espcn_1frame_v3.pt    ultimo_estado_espcn_4frame_v3.pt
└── ultimo_estado_espcn_1frame_v4.pt    ultimo_estado_espcn_4frame_v4.pt
```

- **Checkpoints:** están en `2_entrenamiento/checkpoints/v1` a `v4` de este repositorio. Se copian todos juntos a `MyDrive/TT2/`, sin subcarpetas. Para los de la v1 se aceptan los dos nombres: el original de Drive (`checkpoint_espcn_1frame.pt`) y el del repositorio (`checkpoint_espcn_1frame_v1.pt`). Los archivos `estado_entrenamiento_*_v2.pt` no se usan.
- **`metricas_entrenamiento.xlsx`:** está en `2_entrenamiento/historial/` y solo se necesita para el análisis A.
- **`dataset.zip`:** es el mismo que usan los notebooks de entrenamiento (ver `dataset/README_dataset.md`).

Si falta un archivo, el notebook lo informa y omite solo lo que depende de él. Para leer los modelos desde otra carpeta, cambie `CARPETA_MODELOS` en la primera celda de código.

## Cómo ejecutar

1. Abrir el notebook en Google Colab y elegir un entorno con GPU (*Entorno de ejecución → Cambiar tipo de entorno → GPU T4*) antes de ejecutar cualquier celda.
2. Ejecutar *Entorno de ejecución → Ejecutar todas* y autorizar el acceso a Drive.
3. Si la celda de dependencias informa que instaló otra versión de `torch`, reiniciar la sesión (*Entorno de ejecución → Reiniciar sesión*) y volver a ejecutar todo.

En una T4 tarda unos 15 minutos en total; el análisis D ocupa unos 10. Sin GPU funciona igual, pero mucho más lento.

## Salidas

Se guardan en `MyDrive/TT2/verificacion/`:

| Archivo | Contenido |
| --- | --- |
| `salida_verificacion.txt` | Todo lo que imprime el notebook, incluidas las verificaciones |
| `escenas_evaluacion.csv` | PSNR, SSIM y MAE de cada modelo, del TAA y del bicúbico en las tres escenas |
| `contrastes.csv` | Contrastes pareados de los mejores checkpoints (v1 a v4) y de los últimos estados (v3 y v4) |
| `entrenamiento_500.csv` | PSNR y MAE por posición de entrenamiento, para cada modelo y el bicúbico |
| `brecha_validacion.csv` | Análisis A |
| `regiones_08_09.csv` | Métricas por zona del análisis B |

Una copia de estas salidas, obtenida con los modelos del informe, está en `resultados/` dentro de esta misma carpeta.

## Entorno

Usa las versiones del informe: PyTorch 2.11.0 (preinstalado en Colab en la fecha de los experimentos) y torchmetrics 1.9.0, que el notebook instala con la versión fijada. Con otras versiones de PyTorch los valores pueden diferir en el último decimal.
