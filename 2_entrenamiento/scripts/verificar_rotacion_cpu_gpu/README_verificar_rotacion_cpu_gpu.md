# Rotación de un parche en CPU y en GPU

`verificar_rotacion_cpu_gpu.py` verifica que rotar un parche en 90° produce exactamente el mismo resultado en CPU y en GPU.

## Para qué sirve

En la variante de cuatro cuadros de la v4, las imágenes se precargaron en la memoria de la GPU y el aumento de datos (espejado y rotación en múltiplos de 90°) pasó a ejecutarse allí, en lugar de ejecutarse sobre imágenes PIL en la CPU como en las demás ejecuciones. La prueba comprueba que el cambio de dispositivo no altera los parches, de modo que los ocho entrenamientos de las cuatro ejecuciones siguen siendo comparables en cuanto al aumento de datos (Sección 6.2.3 e Ilustración B3 del informe del trabajo de título).

## Requisitos

- Python 3
- Una GPU con CUDA
- PyTorch, torchvision, Pillow, NumPy y Matplotlib

Puede ejecutarse en Google Colab con un entorno de GPU.

## Uso

```
python verificar_rotacion_cpu_gpu.py
```

No recibe argumentos.

## Funcionamiento

1. Genera un parche RGB de 64×64 píxeles con ruido aleatorio uniforme. El ruido es el caso más exigente, porque cada píxel es independiente de sus vecinos y cualquier interpolación o suavizado se manifestaría como diferencia.
2. Rota el parche 90° por dos rutas que parten de la misma imagen:
   - **CPU:** `torchvision.transforms.functional.rotate` sobre la imagen PIL, que convierte después a tensor.
   - **GPU:** la misma función sobre el tensor equivalente, alojado en la GPU, que devuelve después a la CPU.
3. Calcula la diferencia absoluta máxima entre ambos resultados.
4. Muestra una figura con el original, las dos rotaciones y un mapa de calor de la diferencia.

## Salida

En la consola, la diferencia máxima y un veredicto. El resultado esperado, y el obtenido en el trabajo, es exactamente 0,0, porque una rotación en múltiplos de 90° de un parche cuadrado solo reordena sus píxeles, sin interpolar.

La figura se abre en una ventana (o se muestra en la celda, en un _notebook_) y no se guarda en archivo.

## Consideraciones

- El parche se genera sin semilla fija, así que cambia en cada ejecución. Como la rotación en 90° es una permutación exacta de los píxeles, el resultado esperado no depende del parche.
- La prueba cubre la rotación, que es la transformación que podría introducir interpolación. El espejado horizontal también es una permutación exacta de los píxeles.
