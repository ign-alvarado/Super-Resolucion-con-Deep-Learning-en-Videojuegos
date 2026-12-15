# Verificación de resultados y análisis complementarios

`TT2_VERIFICACION.ipynb` comprueba que los modelos guardados reproducen los valores publicados en el informe del trabajo de título y calcula cuatro análisis complementarios. No entrena ningún modelo ni modifica archivos existentes, y solo escribe en una carpeta nueva de resultados.

Los contrastes que recalcula son los de H1, la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro.

## Qué verifica

| Tabla del informe | Qué se recalcula |
| --- | --- |
| Tablas 19, 20 y 21 | PSNR, SSIM y MAE de los ocho mejores _checkpoints_, del TAA y del bicúbico en las tres escenas de evaluación |
| Tabla 24 | Diferencia media, t(2), p bilateral y $d_z$ de los ocho contrastes de H1 (cuatro ejecuciones por dos métricas) |
| Tabla 25 | Intervalo de confianza al 95 % de la diferencia de PSNR y de SSIM |
| Tabla 11 | PSNR medio del bicúbico en entrenamiento (38,70 dB) y en evaluación (33,26 dB) |
| Tablas C8 y C9 | PSNR, SSIM y MAE de las regiones 08 y 09 de la escena 03, medidos sobre las reconstrucciones en 8 bits |

En el informe, los 200 valores recalculados coinciden con los publicados, cinco de ellos con una diferencia de una unidad en el último decimal (Sección 7.10). Cada valor se marca `OK` si coincide con el informe al mismo número de decimales, `OK (±1)` si difiere en una unidad del último decimal y `DIFERENCIA` en otro caso. Las diferencias de una unidad son esperables entre ejecuciones en GPU o con otra versión de PyTorch. La última celda informa cuántos valores coinciden.

La verificación de las Tablas 19 a 21 confirma además que la entrada de 12 canales concatena los cuadros 1 a 4 en ese orden.

## Análisis complementarios

Son descriptivos y se hicieron después de conocer los resultados, de modo que no forman parte del contraste de H1. En el informe, el análisis A corresponde a la Sección 6.1.5; el B, a los Anexos E.5, E.6 y E.8; el C, a la Sección 7.3.2, y el D, al Anexo E.1.

El análisis A mide la brecha entre el PSNR de validación y el de entrenamiento. El PSNR de entrenamiento se obtiene de la pérdida MSE media de cada época, como 10·log10(1 / pérdida), y la brecha es el PSNR de validación menos el de entrenamiento en la mejor época de cada variante. Sirve para ver si la partición por muestra favorece más a una variante que a la otra, aunque en la v1 y la v2 las pérdidas están redondeadas a 4 decimales en la planilla y esas brechas son solo indicativas.

En las regiones 08 y 09 de la escena 03, el análisis B separa el error de cada modelo entre la franja de borde (a 3 px o menos de un borde del _ground truth_) y el interior (a 6 px o más). Calcula el sesgo de color con signo en el interior de cada cara, el porcentaje de píxeles de borde con un sobreimpulso de más de 3 niveles y el error en luminancia frente a crominancia (YCbCr). Entrega también el perfil del borde rojo-verde y el error por fase de PixelShuffle (fila y columna par o impar).

Para ver si elegir el _checkpoint_ por el PSNR de validación cambia la conclusión, el análisis C repite los contrastes de v3 y v4 con el último estado guardado en lugar del mejor _checkpoint_. Con el estado final, el PSNR de la v4 pasa a p = 0,0544.

Sobre las 500 imágenes completas de entrenamiento, el análisis D evalúa todos los modelos y el bicúbico, con el PSNR y el MAE medios, la diferencia con el bicúbico por escena y el porcentaje de posiciones en que cada modelo lo supera. Distingue así si el rendimiento del control al nivel del bicúbico aparece también en los datos de entrenamiento. En ellos, el control queda entre 0,08 y 0,29 dB bajo el bicúbico según la ejecución.

## Archivos necesarios en Google Drive

Todos van en `MyDrive/TT2/`, la carpeta donde los _notebooks_ de entrenamiento guardan sus salidas por defecto:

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

- Los _checkpoints_ están en `2_entrenamiento/checkpoints/v1` a `v4` de este repositorio y se copian todos juntos a `MyDrive/TT2/`, sin subcarpetas. Para los de la v1 se aceptan los dos nombres, el original de Drive (`checkpoint_espcn_1frame.pt`) y el del repositorio (`checkpoint_espcn_1frame_v1.pt`). Los archivos `estado_entrenamiento_*_v2.pt` no se usan.
- `metricas_entrenamiento.xlsx` está en `2_entrenamiento/historial/` y solo se necesita para el análisis A.
- `dataset.zip` es el mismo que usan los _notebooks_ de entrenamiento (ver `dataset/README_dataset.md`).

Si falta un archivo, el _notebook_ lo informa y omite solo lo que depende de él. Para leer los modelos desde otra carpeta, cambie `CARPETA_MODELOS` en la primera celda de código.

## Cómo ejecutar

1. Abrir el _notebook_ en Google Colab y elegir un entorno con GPU (_Entorno de ejecución > Cambiar tipo de entorno > GPU T4_) antes de ejecutar cualquier celda.
2. Ejecutar _Entorno de ejecución > Ejecutar todas_ y autorizar el acceso a Drive.
3. Si la celda de dependencias informa que instaló otra versión de `torch`, reiniciar la sesión (_Entorno de ejecución > Reiniciar sesión_) y volver a ejecutar todo.

En una T4 tarda unos 15 minutos en total, de los que el análisis D ocupa unos 10. Sin GPU funciona igual, pero mucho más lento.

## Salidas

Se guardan en `MyDrive/TT2/verificacion/`:

| Archivo | Contenido |
| --- | --- |
| `salida_verificacion.txt` | Todo lo que imprime el _notebook_, incluidas las verificaciones |
| `escenas_evaluacion.csv` | PSNR, SSIM y MAE de cada modelo, del TAA y del bicúbico en las tres escenas |
| `contrastes.csv` | Contrastes pareados de los mejores _checkpoints_ (v1 a v4) y de los últimos estados (v3 y v4) |
| `entrenamiento_500.csv` | PSNR y MAE por posición de entrenamiento, para cada modelo y el bicúbico |
| `brecha_validacion.csv` | Análisis A |
| `regiones_08_09.csv` | Métricas por zona del análisis B |

Una copia de estas salidas, obtenida con los modelos del informe, está en `resultados/` dentro de esta misma carpeta. Tanto `salida_verificacion.txt` como las salidas guardadas del _notebook_ conservan los encabezados de numeración de tablas de la corrida original, mientras que el código del _notebook_ ya usa la numeración final del informe.

## Entorno

Usa las versiones del informe, PyTorch 2.11.0 (preinstalado en Colab en la fecha de los experimentos) y torchmetrics 1.9.0, que el _notebook_ instala con la versión fijada. Con otras versiones de PyTorch, los valores pueden diferir en el último decimal.
