# Análisis estadístico

`analisis_estadistico.py` realiza el contraste estadístico de la hipótesis H1 en las cuatro ejecuciones de entrenamiento, es decir, si la ESPCN de cuatro cuadros mejora la fidelidad espacial respecto de la ESPCN de un cuadro. Incluye también un análisis de potencia del diseño (Secciones 7.1.4, 7.3 y 8.5 del informe del trabajo de título).

## Para qué sirve

Aplica el criterio de tres vías que fija la primera parte del trabajo de título (TT1, sección 5.4.4; Secciones 5.1.4 y 7.1.4 del informe) a cada ejecución de entrenamiento (v1 a v4) y a cada métrica (PSNR y SSIM), con la escena como unidad de análisis (n = 3). La v1 es la ejecución preespecificada, que quedó comprometida por el defecto del mecanismo de reducción de la tasa de aprendizaje (Sección 6.3.3), y la v2, la v3 y la v4 son análisis de sensibilidad que se interpretan por separado.

La mejor estimación disponible, en la que se apoya la lectura principal del informe, no la calcula este _script_. Proviene de la configuración de la v3 repetida con tres semillas y la calcula `TT2_MF_CONROT_S44.ipynb` (`2_entrenamiento/notebooks/con_rotacion/`), con +0,58 dB de PSNR [-0,17; +1,34] (p = 0,080), también inconcluyente (Sección 7.3.2).

## Requisitos

- Python 3.9 o superior
- NumPy y SciPy (`pip install numpy scipy`)

## Uso

```
python analisis_estadistico.py
```

El _script_ no recibe argumentos, porque los datos están incluidos en él (diccionario `CRUDOS`) y son los valores sin redondear del "Resumen final" de cada _notebook_ de evaluación. Para repetir el cálculo con los valores redondeados que muestran las tablas (PSNR con 2 decimales y SSIM con 4), cambie `USAR_REDONDEADOS` a `True`.

Cada ejecución sobrescribe los tres archivos de salida de la carpeta desde la que se lanza.

## Qué calcula

### Contraste de H1

Para cada ejecución y métrica, a partir de las diferencias por escena (cuatro cuadros menos un cuadro):

| Estadístico | Función en el análisis |
| --- | --- |
| Prueba _t_ de Student pareada, bilateral | Prueba principal |
| Prueba de Wilcoxon de rangos con signo, bilateral y exacta | Solo referencia, porque con n = 3 su valor _p_ mínimo es 0,25 y nunca puede ser significativa |
| $d_z$ de Cohen (media de las diferencias dividida por su desviación estándar) | Tamaño de efecto, usado como descriptor |
| Intervalo de confianza al 95 % de la diferencia media (distribución _t_) | Estimación en la escala de la métrica |
| Intervalo de confianza al 95 % de $d_z$ (distribución _t_ no central) | Base de la clasificación |
| Intervalo _bootstrap_ percentil de $d_z$ (10.000 remuestreos, semilla 42), con el número de remuestreos descartados y de valores distintos obtenidos | Solo descriptivo. El informe no lo usa, porque con tres escenas no aporta información (ver Interpretación) |

### Potencia del diseño

Se calcula una sola vez y no depende de los datos observados. Usa la distribución _t_ no central para la prueba _t_ pareada bilateral con un nivel de significancia de 0,05.

| Cálculo | Resultado |
| --- | --- |
| $d_z$ mínimo detectable con una potencia del 80 % | 3,264 con n = 3; 2,128 con n = 4; 1,682 con n = 5 |
| Potencia con n = 3 para los tamaños de efecto convencionales | 5,6 % con $d_z$ = 0,2; 8,4 % con 0,5; 13,5 % con 0,8 |

Los tamaños de muestra (3 a 5) corresponden al rango de escenas de evaluación que admite el TT1. Los parámetros se ajustan en las constantes `ALFA`, `POTENCIA_OBJETIVO`, `N_POTENCIA` y `DZ_CONVENCIONALES`.

El _script_ tampoco calcula el número de escenas necesario para detectar la convención ilustrativa de 0,25 dB ni otros umbrales, que el informe sitúa entre 14 y 54 escenas según se emplee la dispersión observada o su cota conservadora (Tabla 32, Sección 8.5).

## Criterio de clasificación

La diferencia se calcula como cuatro cuadros menos un cuadro, de modo que un valor positivo favorece a la variante de cuatro cuadros.

| Clasificación | Condición |
| --- | --- |
| A favor de H1 | Diferencia media positiva y _p_ de la prueba _t_ menor que 0,05 o intervalo analítico de $d_z$ que excluye el cero |
| En contra de H1 | Intervalo analítico de $d_z$ contenido en (-0,5; 0,5), un efecto pequeño con intervalo estrecho en torno a cero |
| En contra de H1 (efecto en la dirección opuesta) | Diferencia media negativa y _p_ menor que 0,05 o intervalo de $d_z$ por debajo de cero, es decir, un efecto significativo a favor de la variante de un cuadro |
| Inconcluyente | Cualquier otro caso, en particular un resultado no significativo con intervalo amplio |

El _script_ clasifica cada métrica por separado. Para la ejecución en su conjunto, el informe aplica una regla conjunta (Sección 7.1.4 y fila 8 de la Tabla 30), según la cual una ejecución está a favor de H1 solo si lo está en PSNR y en SSIM. Con esa regla, las cuatro ejecuciones son inconcluyentes. El umbral de ±0,5 para la evidencia en contra (fila 3 de la Tabla 30) se fijó después de conocer los resultados y, con tres escenas, ningún intervalo puede quedar contenido en él. Por eso, con este diseño, H1 no podía refutarse.

Como análisis de sensibilidad, el informe cita el valor _p_ unilateral, que es la mitad del bilateral cuando la diferencia media es positiva. También lee los intervalos de PSNR frente a una convención ilustrativa de mejora mínima relevante de 0,25 dB, definida a posteriori (filas 7 y 9 de la Tabla 30). El _script_ no calcula ninguna de las dos lecturas ni las usa para clasificar.

## Salidas

El _script_ imprime en la consola el detalle de cada ejecución y métrica, una tabla resumen y el análisis de potencia. Además, escribe tres archivos en la carpeta desde la que se ejecuta:

| Archivo | Contenido |
| --- | --- |
| `resultados_estadisticos.md` | Copia exacta de lo que se imprime en la consola. Su primera línea registra las versiones de NumPy y SciPy usadas. Es texto de ancho fijo y conviene leerlo sin renderizar |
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
| `boot_inf`, `boot_sup` | Intervalo _bootstrap_ de $d_z$ |
| `boot_validos`, `boot_descartados`, `boot_valores_distintos` | Remuestreos válidos, descartados y número de valores distintos de $d_z$ |
| `veredicto` | Clasificación según el criterio de tres vías |

Columnas de `resultados_potencia.csv`:

| Columna | Significado |
| --- | --- |
| `analisis` | `dz_minimo_detectable` o `potencia` |
| `n`, `alfa` | Número de escenas y nivel de significancia |
| `d_z` | Tamaño de efecto, que es el resultado en `dz_minimo_detectable` y el dato de entrada en `potencia` |
| `potencia` | Potencia, que es el dato de entrada en `dz_minimo_detectable` y el resultado en `potencia` |

## Reproducibilidad

El _bootstrap_ usa una semilla fija, por lo que el _script_ produce los mismos resultados en cada ejecución. Se comprobó con dos entornos (NumPy 2.4.6 con SciPy 1.17.1, y NumPy 2.5.3 con SciPy 1.18.1), y los valores coinciden hasta la precisión de la aritmética de punto flotante, con clasificaciones idénticas.

## Interpretación y limitaciones

Cohen (1988, pp. 48–49) distingue $d_z$ de la $d$ de muestras independientes, y ambas se relacionan por $d_z = d/\sqrt{2(1-r)}$. Sus convenciones de efecto pequeño, mediano y grande (0,2, 0,5 y 0,8) se definieron para $d$, así que su aplicación a $d_z$ es solo aproximada, y con tres escenas $d_z$ tiene además un sesgo positivo (Cohen, 1988, p. 66). Por eso el informe interpreta el resultado a partir de la diferencia media y su intervalo, no de la etiqueta del tamaño de efecto.

Con tres diferencias del mismo signo, el intervalo _bootstrap_ no puede contener el cero, cualesquiera sean los datos. Los remuestreos que repiten tres veces la misma escena tienen desviación estándar nula y se descartan (1.061 de 10.000 en este conjunto de datos), y los válidos solo producen siete valores distintos de $d_z$, de modo que sus percentiles no describen una distribución continua.

El análisis de potencia es un análisis de sensibilidad del diseño, que indica qué efecto podría detectar la prueba con cada número de escenas. No es una potencia "observada" calculada a partir del $d_z$ de la muestra ni permite anticipar el resultado de un experimento con más escenas, y los tamaños de efecto convencionales que usa como referencia tienen la misma reserva que las convenciones de Cohen. Tanto la prueba _t_ como el análisis de potencia suponen que las diferencias siguen una distribución normal, algo que con tres observaciones no puede verificarse. Además, las ocho combinaciones de ejecución y métrica se contrastan sin corrección por comparaciones múltiples.
