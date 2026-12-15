# Inspección de _checkpoints_

`analizar_checkpoints.py` inspecciona los _checkpoints_ de PyTorch de una carpeta y resume su contenido, sin necesidad de tener PyTorch instalado.

## Para qué sirve

Los _checkpoints_ guardan, además de los pesos del modelo, el estado del optimizador y del mecanismo de reducción de la tasa de aprendizaje. Leerlos permite verificar independientemente varias afirmaciones del informe del trabajo de título (Secciones 6.3.3 y 6.3.5 y Anexo B.5):

- el mejor PSNR de validación y la época en que se obtuvo;
- el tamaño de lote y la división entre entrenamiento y validación, deducidos de los pasos del optimizador por época;
- la tasa de aprendizaje al momento del mejor _checkpoint_;
- el parámetro `mode` del mecanismo de reducción de la tasa, que permitió detectar que en las ejecuciones v1 y v2 operaba en modo de minimización aunque monitoreaba el PSNR, una métrica que se maximiza;
- el número de parámetros de cada arquitectura, 26.796 con un cuadro y 41.196 con cuatro.

## Requisitos

- Python 3.8 o superior
- NumPy (`pip install numpy`)

No requiere PyTorch.

## Uso

```
python analizar_checkpoints.py --dir RUTA_CARPETA
```

| Opción | Efecto |
| --- | --- |
| `--dir` | Carpeta con los archivos `.pt` o `.pth` (por defecto, la carpeta del _script_) |
| `--pesos` | Agrega estadísticas por tensor de pesos: media, desviación estándar, mínimo, máximo y norma |
| `--csv RUTA` | Exporta el resumen a CSV |
| `--json RUTA` | Exporta el resultado completo a JSON |

El _script_ no recorre subcarpetas. En el repositorio, los _checkpoints_ están separados por ejecución (`checkpoints/v1` a `checkpoints/v4`) y por análisis a posteriori (`sin_rotacion`, `con_rotacion`, `copias` y `degradacion`), así que hay que ejecutarlo una vez por carpeta o copiar los archivos a una carpeta común para obtener una sola tabla comparativa. En esta misma carpeta, `resultados.md` guarda la salida de consola obtenida sobre los ocho mejores _checkpoints_ de las ejecuciones v1 a v4.

## Funcionamiento

1. Lee cada archivo sin ejecutar código arbitrario. Un archivo `.pt` es un zip que contiene un _pickle_ con la estructura del objeto y, por separado, los datos de cada tensor. Como un _pickle_ puede ejecutar código al cargarse, el _script_ usa un deserializador restringido que solo acepta un conjunto conocido de clases de PyTorch, NumPy y `collections`, y reconstruye los tensores como arreglos de NumPy. Solo admite el formato que usa `torch.save` desde PyTorch 1.6.
2. Para cada _checkpoint_ muestra:
   - los valores escalares guardados (época, mejor PSNR y contadores), con el PSNR en su valor exacto;
   - la arquitectura inferida por la forma de los pesos, el número de parámetros, una huella SHA-256 de los pesos y si contienen valores NaN o infinitos;
   - la tasa de aprendizaje y los pasos del optimizador, y de ellos los pasos por época;
   - el estado completo del mecanismo de reducción de la tasa.
3. Avisa de tres inconsistencias posibles:
   - un mecanismo en modo `min` que convive con un PSNR, que es una métrica a maximizar;
   - un _checkpoint_ sin contador de épocas sin mejora;
   - una diferencia entre el mejor valor del mecanismo y el mejor PSNR guardado.
4. Resume la comparación ordenando los _checkpoints_ por mejor PSNR y destaca el mejor.

## Interpretación

El campo `epoch` empieza en 0, de modo que la época 14 guardada corresponde a la 15.ª del entrenamiento. Los pasos por época se deducen solo si el número total de pasos es múltiplo exacto de las épocas completadas, y en los _checkpoints_ de las cuatro ejecuciones de entrenamiento (v1 a v4) son 563 (9.000 muestras de entrenamiento en lotes de 16) o 1.125 (18.000 muestras). La tasa de aprendizaje que se informa es la del momento en que se guardó el mejor _checkpoint_, no la del final del entrenamiento.

La nota sobre el reordenamiento PixelShuffle y los cuadros apilados es una inferencia a partir de las formas de los pesos, no una lectura del código del modelo. La red de cuatro copias del cuadro 1 tiene la misma arquitectura que la variante de cuatro cuadros, así que la forma de sus pesos no permite distinguirlas.
