# Análisis del halo del efecto _glow_

`analizar_halo_bloom.py` cuantifica la diferencia de halo del efecto _glow_ (resplandor alrededor de las zonas brillantes) entre las capturas de baja resolución y el _ground truth_.

## Para qué sirve

Durante la captura se observó que el halo de los objetos emisivos era más ancho a 540p que a 2160p. El _script_ mide si la diferencia entre las capturas de 540p y el _ground truth_ se concentra en la zona del halo, un resultado compatible con un halo distinto según la resolución y no con una diferencia general entre las imágenes. Mide la concentración del error, pero no su causa. Su resultado motivó desactivar el _glow_ en las trece escenas del _dataset_ (Sección 5.5.3 y Anexo A.4 del informe del trabajo de título).

Está ajustado a una captura de prueba de la escena `3d_primitives.tscn`, de la demo Tonemapping and Color Correction. Los umbrales de detección de la región emisiva corresponden al color de sus objetos emisivos, y como la esfera y el cubo emisivos comparten ese color y se tocan, el _script_ los detecta como una sola región.

## Requisitos

- Python 3
- Pillow, NumPy, SciPy y Matplotlib (`pip install pillow numpy scipy matplotlib`)
- scikit-image, opcional, para que `reporte_halo.txt` incluya PSNR y SSIM (`pip install scikit-image`)

## Uso

```
python analizar_halo_bloom.py GT.png TAA540P.png FRAME1.png --out carpeta_salida
```

Los tres archivos se leen como argumentos posicionales y deben darse en ese orden.

| Argumento | Descripción |
| --- | --- |
| `GT.png` | _Ground truth_ a alta resolución (3840×2160 en la captura de prueba). Se reescala a la resolución de `TAA540P.png`, por lo que debe tener la misma relación de aspecto |
| `TAA540P.png` | Captura con TAA a 540p |
| `FRAME1.png` | Cuadro n = 1 con _jitter_ y sin TAA, a la misma resolución que la captura con TAA. Si difieren, el _script_ termina con un mensaje de error |
| `--out` | Carpeta de salida (por defecto, `halo_report`) |
| `--dilate` | Ancho de la banda del halo, en píxeles de la resolución baja (por defecto, 25) |

## Funcionamiento

1. Convierte las tres imágenes a RGB de 8 bits y reduce el _ground truth_ a la resolución de la captura con TAA (540p) con filtro de Lanczos.
2. Calcula la luma de las tres imágenes con los coeficientes de la norma Rec. 709, aplicados directamente sobre los valores sRGB de 8 bits (0 a 255) y sin linealizar la codificación. El resultado aproxima el brillo y no es la luminancia física, aunque `reporte_halo.txt` y las figuras lo llaman luminancia por simplicidad.
3. Detecta la región emisiva solo en el _ground truth_ reducido mediante umbrales de color y brillo (luma mayor que 190, R mayor que 180, G mayor que 170 y R menos B mayor que 10) y conserva la región conectada más grande. La región y la banda del paso siguiente se calculan una sola vez y se aplican a las tres imágenes.
4. Construye por dilatación morfológica una banda de `--dilate` píxeles alrededor de la región, sin incluir la propia región. La dilatación usa el elemento estructurante por defecto de SciPy, con conectividad en cruz, de modo que la banda alcanza `--dilate` píxeles en horizontal y vertical y menos en las diagonales (forma romboidal). La banda incluye cualquier píxel vecino a la región, como el fondo, el suelo u otros objetos, y no solo el halo.
5. Calcula la diferencia de luma de cada captura de 540p respecto del _ground truth_ (captura menos _ground truth_, de modo que un valor positivo indica una captura más brillante) y la promedia con signo dentro de la banda y en toda la imagen. La razón es la diferencia media de la banda dividida por el valor absoluto de la diferencia media global (`diff en halo / |diff global|`).
6. Calcula el perfil radial de luma, la luma media según la distancia euclidiana a la región emisiva, en intervalos de 1 píxel desde 0 hasta 59. El intervalo 0 contiene todo el interior de la región, y los siguientes son anillos exteriores con cualquier píxel a esa distancia.
7. Si scikit-image está disponible, calcula el PSNR y el SSIM globales sobre la luma, con un rango de datos de 255.

## Salidas

| Archivo | Contenido |
| --- | --- |
| `reporte_halo.txt` | Número de píxeles de la región emisiva y de la banda, diferencias medias, razones, conclusión automática y, si corresponde, PSNR y SSIM |
| `heatmap_diferencias.png` | Recorte alrededor de la región emisiva con cuatro paneles: _ground truth_ reducido, captura con TAA, diferencia TAA menos _ground truth_ y diferencia Frame1 menos _ground truth_ (rojo, más brillante que el GT; azul, más oscuro; escala fija de -40 a 40) |
| `perfil_radial_halo.png` | Perfil radial de luma de las tres imágenes, con el 0 del eje x en el interior de la región emisiva |

Las salidas de la captura de prueba están en `1_captura/resultados/analisis_halo_bloom/`. En ella, la región emisiva tiene 38.847 píxeles y la banda, 21.962. La diferencia media de luma es de +10,20 en la banda frente a +0,71 en toda la imagen con TAA (razón de 14,3), y de +9,20 frente a +0,67 con el cuadro 1 (razón de 13,7) (Tabla 9 del informe).

## Interpretación y limitaciones

- La conclusión automática de `reporte_halo.txt` exige que el valor absoluto de la diferencia en la banda supere el doble del valor absoluto de la diferencia global en al menos una de las capturas. Es un criterio simple, que no considera el signo y no es una prueba estadística. Cuando se cumple, el archivo indica que la diferencia se concentra en la banda y que su signo muestra si la captura es más brillante (+) o más oscura (-) que el GT, y cuando no se cumple, que no se detecta esa concentración.
- La razón entre la banda y la imagen completa compara promedios con signo y depende del ancho de banda elegido, por lo que mide la concentración del error y no la magnitud física del efecto. Cuando la diferencia global es muy cercana a cero, la razón se vuelve inestable y conviene guiarse por las diferencias absolutas y el mapa de calor.
- El PSNR y el SSIM se calculan sobre la luma, a 540p y con el efecto activo, y no son comparables con las métricas de la evaluación final.
- Para aplicarlo a otra escena hay que ajustar los umbrales de color de `detect_emissive_mask`.
