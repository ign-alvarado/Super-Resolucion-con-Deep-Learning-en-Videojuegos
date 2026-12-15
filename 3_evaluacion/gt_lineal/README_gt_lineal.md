# Ground truth reducido en valores lineales

`gt_lineal.py` comprueba cuánto depende el resultado de cómo se redujo el _ground truth_ de 2160p a 1080p. El _ground truth_ del estudio se obtuvo con un filtro de caja de 2x2 sobre valores sRGB de 8 bits (Sección 5.6.1 y Anexo E.15 del informe). Este _script_ lo vuelve a reducir en valores lineales (decodificación sRGB, promedio de 2x2 y recodificación) y compara ambas versiones.

Es un análisis a posteriori y descriptivo, sin umbral fijado de antemano, que no modifica la clasificación de H1.

## Método

- En la verificación previa, el filtro de caja de Pillow sobre sRGB reproduce exactamente el _ground truth_ de 1080p del _dataset_ (diferencia máxima de 0 niveles en las tres escenas).
- PSNR, MAE y diferencia con signo entre el _ground truth_ usado y el reducido en valores lineales, en cada escena de evaluación y en las regiones 07, 08 y 09 de la escena 03.
- Con `--modelos`, diferencia de PSNR entre variantes (cuatro cuadros menos un cuadro) en la escena 03 para las semillas 42, 43 y 44 con rotación (Anexo E.4), frente a ambos _ground truth_. Las reconstrucciones son los PNG de 8 bits guardados por los _notebooks_, por lo que el PSNR puede diferir en una o dos centésimas del calculado sobre la salida en punto flotante.

## Resultado

| Zona | PSNR entre ambos _ground truth_ (dB) |
|---|---|
| Escena 01 | 43,69 |
| Escena 02 | 53,05 |
| Escena 03 | 49,83 |
| Región 08, escena 03 | 48,30 |

En la escena 03, la ventaja media de la fusión pasa de +0,81 a +0,88 dB con el _ground truth_ lineal (+0,08 dB), de +0,68 a +0,71 dB en la región 08 y de -0,39 a -0,38 dB en la región 09 (+0,02 dB sin redondeo previo). La reducción sobre valores sRGB no explica el halo de las regiones 08 y 09 y penaliza levemente a la variante de cuatro cuadros.

## Archivos

| Archivo | Contenido |
|---|---|
| `gt_lineal.py` | _Script_ |
| `resultados/gt_lineal_resultados.csv` | Comparación entre ambos _ground truth_, por escena y región |
| `resultados/gt_lineal_modelos_escena03.csv` | Diferencia entre variantes con cada _ground truth_, por semilla y zona |
| `resultados/eval_escenaN_posicion_1_gt_1080p_lineal.png` | _Ground truth_ reducido en valores lineales |

## Ejecución

```
python gt_lineal.py --entrada <carpeta con los ground truth> --salida resultados --modelos <carpeta con las reconstrucciones>
```

La carpeta `--entrada` debe reunir los seis PNG `eval_escenaN_posicion_1_gt.png` y `eval_escenaN_posicion_1_gt_1080p.png` (N = 1, 2, 3), y `--modelos`, los seis `sr_espcn_{1frame,4frame}_conrot_s{42,43,44}_escena03.png` (repartidos en las subcarpetas `Resultados_*` de `3_evaluacion/resultados/con_rotacion/`). Requiere `numpy` y `Pillow`.
