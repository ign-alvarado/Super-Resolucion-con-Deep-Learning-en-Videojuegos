# Análisis estadístico

Realiza el contraste estadístico de la hipótesis H1 del TT2: si la ESPCN de cuatro cuadros mejora la fidelidad espacial respecto de la ESPCN de un cuadro. Incluye, además, un análisis de potencia del diseño.

## Para qué sirve

Aplica el criterio de tres vías que fija el TT1 (sección 5.4.4; Secciones 5.1.4 y 7.1.4 del informe) a cada ejecución de entrenamiento (v1 a v4) y a cada métrica (PSNR y SSIM), con la escena como unidad de análisis (n = 3). La ejecución v1 es la principal; v2, v3 y v4 son análisis de sensibilidad y se analizan por separado.

## Requisitos

- Python 3.9 o superior
- NumPy y SciPy (`pip install numpy scipy`)

## Uso

```
python analisis_estadistico.py
```

No recibe argumentos. Los datos están incluidos en el script (diccionario `CRUDOS`): son los valores sin redondear del "Resumen final" de cada _notebook_ de evaluación. Para repetir el cálculo con los valores redondeados que muestran las tablas (PSNR con 2 decimales, SSIM con 4), cambie `USAR_REDONDEADOS` a `True`.

Cada ejecución sobrescribe los tres archivos de salida de la carpeta desde la que se lanza.

## Qué calcula

### Contraste de H1

Para cada ejecución y métrica, a partir de las diferencias por escena (cuatro cuadros menos un cuadro):

| Estadístico | Función en el análisis |
| --- | --- |
| Prueba _t_ de Student pareada, bilateral | Prueba principal |
| Prueba de Wilcoxon de rangos con signo, bilateral y exacta | Solo referencia: con n = 3 su valor _p_ mínimo es 0,25, así que nunca puede ser significativa |
| $d_z$ de Cohen (media de las diferencias dividida por su desviación estándar) | Tamaño de efecto, usado como descriptor |
| Intervalo de confianza al 95 % de la diferencia media (distribución _t_) | Estimación en la escala de la métrica |
| Intervalo de confianza al 95 % de $d_z$ (distribución _t_ no central) | Base de la clasificación |
| Intervalo bootstrap percentil de $d_z$ (10.000 remuestreos, semilla 42), con el número de remuestreos descartados y de valores distintos obtenidos | Solo descriptivo |

### Potencia del diseño

Se calcula una sola vez y no depende de los datos observados. Usa la distribución _t_ no central para la prueba _t_ pareada bilateral con un nivel de significancia de 0,05.

| Cálculo | Resultado |
| --- | --- |
| $d_z$ mínimo detectable con una potencia del 80 % | 3,264 con n = 3; 2,128 con n = 4; 1,682 con n = 5 |
| Potencia con n = 3 para los tamaños de efecto convencionales | 5,6 % con $d_z$ = 0,2; 8,4 % con 0,5; 13,5 % con 0,8 |

Los tamaños de muestra (3 a 5) corresponden al rango de escenas de evaluación que admite el TT1. Los parámetros se ajustan en las constantes `ALFA`, `POTENCIA_OBJETIVO`, `N_POTENCIA` y `DZ_CONVENCIONALES`.

## Criterio de clasificación

La diferencia se calcula como cuatro cuadros menos un cuadro, de modo que un valor positivo favorece a la variante de cuatro cuadros.

| Clasificación | Condición |
| --- | --- |
| A favor de H1 | Diferencia media positiva y, además, _p_ de la prueba _t_ menor que 0,05 o intervalo analítico de $d_z$ que excluye el cero |
| En contra de H1 | Intervalo analítico de $d_z$ contenido en (−0,5; 0,5), es decir, un efecto pequeño con intervalo estrecho en torno a cero |
| En contra de H1 (efecto en la dirección opuesta) | Diferencia media negativa y, además, _p_ menor que 0,05 o intervalo de $d_z$ por debajo de cero: un efecto significativo a favor de la variante de un cuadro |
| Inconcluyente | Cualquier otro caso, en particular un resultado no significativo con intervalo amplio |

El script clasifica cada métrica por separado. Para la ejecución en su conjunto, el informe aplica una regla conjunta (Sección 7.1.4 y fila 8 de la Tabla 40): una ejecución está a favor de H1 solo si lo está en PSNR y en SSIM. Con esa regla, las cuatro ejecuciones son inconcluyentes. El umbral de ±0,5 para la evidencia en contra se fijó después de conocer los resultados y, con tres escenas, ningún intervalo puede quedar contenido en él.

Como análisis de sensibilidad, el informe cita el valor _p_ unilateral, que es la mitad del bilateral cuando la diferencia media es positiva. El script no lo calcula ni lo usa para clasificar.

## Salidas

El script imprime en la consola el detalle de cada ejecución y métrica, una tabla resumen y el análisis de potencia. Además, escribe tres archivos en la carpeta desde la que se ejecuta:

| Archivo | Contenido |
| --- | --- |
| `resultados_estadisticos.md` | Copia exacta de lo que se imprime en la consola. Su primera línea registra las versiones de NumPy y SciPy usadas. Es texto de ancho fijo: conviene leerlo sin renderizar |
| `resultados_estadisticos.csv` | Una fila por ejecución y métrica (ocho filas), con los valores sin redondear |
| `resultados_potencia.csv` | Una fila por cálculo de potencia (seis filas) |

Columnas de `resultados_estadisticos.csv`:

| Columna | Significado |
| --- | --- |
| `metrica`, `ejecucion` | Métrica (PSNR o SSIM) y ejecución (v1 a v4) |
| `delta_media`, `delta_de` | Media y desviación estándar muestral de las diferencias |
| `t`, `p_t` | Estadístico y valor _p_ de la prueba _t_ pareada |
| `p_wilcoxon` | Valor _p_ de la prueba de Wilcoxon |
| `d_z` | Tamaño de efecto |
| `ic_delta_inf`, `ic_delta_sup` | Intervalo de confianza de la diferencia media |
| `ic_dz_inf`, `ic_dz_sup` | Intervalo de confianza analítico de $d_z$ |
| `boot_inf`, `boot_sup` | Intervalo bootstrap de $d_z$ |
| `boot_validos`, `boot_descartados`, `boot_valores_distintos` | Remuestreos válidos, descartados y número de valores distintos de $d_z$ |
| `veredicto` | Clasificación según el criterio de tres vías |

Columnas de `resultados_potencia.csv`:

| Columna | Significado |
| --- | --- |
| `analisis` | `dz_minimo_detectable` o `potencia` |
| `n`, `alfa` | Número de escenas y nivel de significancia |
| `d_z` | Tamaño de efecto: el resultado en `dz_minimo_detectable`, el dato de entrada en `potencia` |
| `potencia` | Potencia: el dato de entrada en `dz_minimo_detectable`, el resultado en `potencia` |

## Reproducibilidad

El bootstrap usa una semilla fija, por lo que el script produce los mismos resultados en cada ejecución. Se comprobó con dos entornos (NumPy 2.4.6 con SciPy 1.17.1, y NumPy 2.5.3 con SciPy 1.18.1): los valores coinciden hasta la precisión de la aritmética de punto flotante y las clasificaciones son idénticas.

## Interpretación y limitaciones

- **$d_z$ y las convenciones de Cohen.** Cohen (1988, p. 48) distingue $d_z$ de la $d$ de muestras independientes; ambas se relacionan por $d_z = d/\sqrt{2(1-r)}$. Las convenciones de efecto pequeño, mediano y grande (0,2, 0,5 y 0,8) se definieron para $d$, así que su aplicación a $d_z$ es solo aproximada. Con tres escenas, $d_z$ tiene además un sesgo positivo. Por eso el TT2 interpreta el resultado a partir de la diferencia media y su intervalo, no de la etiqueta del tamaño de efecto.
- **Intervalo bootstrap.** Con tres diferencias del mismo signo no puede contener el cero, cualesquiera sean los datos. Los remuestreos que repiten tres veces la misma escena tienen desviación estándar nula y se descartan (1.061 de 10.000 en este conjunto de datos). Los remuestreos válidos solo producen siete valores distintos de $d_z$, de modo que sus percentiles no describen una distribución continua.
- **Potencia.** Es un análisis de sensibilidad del diseño: indica qué efecto podría detectar la prueba con cada número de escenas. No es una potencia "observada" calculada a partir del $d_z$ de la muestra, y no permite anticipar el resultado de un experimento con más escenas. Los tamaños de efecto convencionales que usa como referencia están sujetos a la reserva del primer punto.
- **Supuestos de la prueba _t_.** Supone que las diferencias siguen una distribución normal, algo que con tres observaciones no puede verificarse. El análisis de potencia descansa en el mismo supuesto.
- **Comparaciones múltiples.** Las ocho combinaciones de ejecución y métrica se contrastan sin corrección por comparaciones múltiples.