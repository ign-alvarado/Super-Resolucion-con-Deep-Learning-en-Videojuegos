# Script Analisis de Halo y Bloom en Godot

Cuantifica la diferencia de halo del efecto _glow_ (resplandor alrededor de las zonas brillantes) entre las capturas de baja resolución y el _ground truth_.

## Para qué sirve

Durante la captura se observó que el halo de los objetos emisivos era más ancho a 540p que a 2160p. Este script mide si la diferencia entre las capturas de 540p y el _ground truth_ se concentra en la zona del halo, lo que es compatible con un halo distinto y no con una diferencia general entre las imágenes. El script mide la concentración del error, pero no demuestra por sí solo la causa del efecto. Su resultado motivó desactivar el _glow_ en las trece escenas del _dataset_.

Está ajustado a una captura de prueba de la escena `3d_primitives.tscn`, de la demo Tonemapping and Color Correction. Los umbrales de detección de la región emisiva corresponden al color de los objetos emisivos. En esa escena, la esfera y el cubo emisivos comparten el mismo color y se tocan, por lo que el script los detecta como una sola región.

## Requisitos

- Python 3
- Pillow, NumPy, SciPy y Matplotlib (`pip install pillow numpy scipy matplotlib`)
- scikit-image (opcional; si está instalado, el reporte incluye PSNR y SSIM): `pip install scikit-image`

## Uso

```
python analizar_halo_bloom.py GT.png TAA540P.png FRAME1.png --out carpeta_salida
```

Los tres archivos deben darse en ese orden, ya que se leen como argumentos posicionales.

| Argumento | Descripción |
| --- | --- |
| `GT.png` | _Ground truth_ a alta resolución (3840×2160 en la captura de prueba). Se reescala a la resolución de `TAA540P.png`, por lo que debe tener la misma relación de aspecto |
| `TAA540P.png` | Captura con TAA a 540p |
| `FRAME1.png` | Cuadro n = 1 con _jitter_ y sin TAA, a la misma resolución que la captura con TAA (si difieren, el script termina con un mensaje de error) |
| `--out` | Carpeta de salida (por defecto, `halo_report`) |
| `--dilate` | Ancho de la banda del halo, en píxeles de la resolución baja (por defecto, 25) |

## Funcionamiento

1. Convierte las tres imágenes a RGB de 8 bits y reduce el _ground truth_ a la resolución de la captura con TAA (540p) con filtro de Lanczos.
2. Calcula la luma de las tres imágenes con los coeficientes de la norma Rec. 709. Los coeficientes se aplican directamente sobre los valores sRGB de 8 bits (0–255), sin linealizar la codificación, por lo que no corresponde a luminancia física lineal. En el reporte y en las figuras se la llama luminancia por simplicidad.
3. Detecta la región emisiva solo en el _ground truth_ (ya reducido) mediante umbrales de color y brillo (luma mayor a 190, R mayor a 180, G mayor a 170 y R menos B mayor a 10), y conserva la región conectada más grande. Esa región y la banda del paso siguiente se calculan una sola vez, y las mismas máscaras se aplican a las tres imágenes.
4. Construye una banda de `--dilate` píxeles alrededor de la región por dilatación morfológica, excluyendo la propia región. La dilatación usa el elemento estructurante por defecto de SciPy (conectividad en cruz), por lo que la banda alcanza `--dilate` píxeles en horizontal y vertical, pero menos en las diagonales (forma romboidal, no circular). La banda incluye cualquier píxel vecino a la región, como fondo, suelo u otros objetos, y no solo el halo.
5. Calcula la diferencia de luminancia de cada captura de 540p respecto al _ground truth_ (captura menos _ground truth_, por lo que un valor positivo significa que la captura es más brillante) y promedia con signo dentro de la banda y en toda la imagen. La razón se calcula como la diferencia media de la banda dividida por el valor absoluto de la diferencia media global (`diff en halo / |diff global|`).
6. Calcula el perfil radial de luminancia, es decir, la luminancia media en función de la distancia euclidiana a la región emisiva, en intervalos de 1 píxel desde 0 hasta 59. El intervalo 0 contiene todos los píxeles de la propia región (su interior completo, no solo el borde), y los siguientes son anillos exteriores que incluyen cualquier píxel a esa distancia (halo, fondo, suelo u otros objetos).
7. Si scikit-image está disponible, calcula el PSNR y el SSIM globales sobre la luminancia (rango de datos 255).

## Salidas

| Archivo | Contenido |
| --- | --- |
| `reporte_halo.txt` | Número de píxeles de la región emisiva y de la banda, diferencias medias, razones, conclusión automática y, si corresponde, PSNR y SSIM |
| `heatmap_diferencias.png` | Recorte alrededor de la región emisiva con cuatro paneles: _ground truth_ reducido, captura con TAA, diferencia TAA menos _ground truth_ y diferencia Frame1 menos _ground truth_ (rojo, más brillante que el GT; azul, más oscuro; escala fija de −40 a 40) |
| `perfil_radial_halo.png` | Perfil radial de luminancia de las tres imágenes (en el eje x, 0 corresponde al interior de la región emisiva) |

## Interpretación y limitaciones

- La conclusión automática del reporte se basa en un criterio simple: el valor absoluto de la diferencia en la banda debe superar al doble del valor absoluto de la diferencia global en al menos una de las capturas. El criterio no considera el signo y no es una prueba estadística. Cuando se cumple, el reporte indica que la diferencia se concentra en la banda alrededor de la región emisiva y que el signo de las diferencias muestra si la captura es más brillante (+) o más oscura (−) que el GT. Es compatible con un halo distinto, pero no demuestra por sí sola la causa del efecto. Cuando no se cumple, el reporte indica que no se detecta una concentración del error en el halo.
- La razón entre la banda y la imagen completa compara promedios con signo y depende del ancho de banda elegido. Debe leerse como una medida de concentración del error, no como la magnitud física del efecto. Cuando la diferencia global es muy cercana a cero, la razón se vuelve inestable, por lo que en ese caso conviene guiarse por las diferencias absolutas y el mapa de calor.
- El PSNR y el SSIM se calculan sobre luminancia, a 540p y con el efecto activo, y no son comparables con las métricas de la evaluación final.
- Para aplicarlo a otra escena hay que ajustar los umbrales de color de `detect_emissive_mask`.