# Verificación del sentido de los desplazamientos del _jitter_

`TT2_EJE_Y.ipynb` comprueba en el _dataset_ el sentido con que se aplicaron los desplazamientos sub-píxel de cada cuadro de la ráfaga. Es un análisis a posteriori y descriptivo, sin entrenamiento, que no interviene en el contraste de H1 (Sección 5.3.3 y Tabla 11 del informe del trabajo de título). H1 es la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro.

## Desplazamientos nominales

Cada cuadro _n_ de la ráfaga se capturó con un desplazamiento oₙ = (h₂(n) - 1/2, h₃(n) - 1/2), en píxeles de 540p, donde hᵦ(n) es el inverso radical de Halton en base _b_:

| Cuadro | X (px) | Y (px) |
| --- | --- | --- |
| 1 | 0,0000 | -0,1667 |
| 2 | -0,2500 | +0,1667 |
| 3 | +0,2500 | -0,3889 |
| 4 | -0,3750 | -0,0556 |

## Método

1. Una autoprueba con una imagen sintética de desplazamiento conocido fija el signo que devuelve `phase_cross_correlation`, para no depender de su documentación.
2. La copia a 1080p del _ground truth_ (`*_gt_1080p.png`) se reduce a 540p promediando bloques de 2x2.
3. Cada cuadro de la ráfaga se registra contra esa referencia con `phase_cross_correlation` de scikit-image (ventana de Hann, sin normalización por fase y sobremuestreo de 100), en escala de grises, en las 500 posiciones de entrenamiento y las 3 de evaluación.
4. Del desplazamiento del contenido se obtiene la posición de muestreo de cada cuadro, que es la opuesta, en coordenadas de imagen (X hacia la derecha, Y hacia abajo).

## Salidas

| Archivo | Contenido |
|---|---|
| `eje_y_registros.csv` | Posición de muestreo medida (`x`, `y`) por conjunto, escena y cuadro, redondeada a 0,01 px |
| `eje_y_resumen.csv` | Por conjunto y cuadro, mediana de la posición de muestreo, desplazamiento nominal y porcentaje de posiciones en que ambos tienen el mismo signo |

Las columnas `x_mediana`, `y_mediana`, `x_mismo_signo_%` e `y_mismo_signo_%` se refieren a la posición de muestreo y no al desplazamiento del contenido. Como la posición de muestreo es -oₙ, un porcentaje de mismo signo cercano a 0 % indica que el cuadro sigue el patrón esperado. Un valor medido de exactamente 0 también cuenta como signo distinto, de modo que el resumen puede mostrar como correcto un cuadro sin desplazamiento en ese eje, como el cuadro 2 de la escena de evaluación 01. La conclusión automática de la última celda está formulada en esos mismos términos.

## Resultado

Los desplazamientos nominales oₙ coinciden en signo con el desplazamiento del contenido en coordenadas de imagen (X hacia la derecha, Y hacia abajo), de modo que la posición de muestreo de cada cuadro es la opuesta, -oₙ.

El patrón se recupera con claridad en 7 de las 10 escenas de entrenamiento, pero no en las 02, 03 y 06. En evaluación se recupera en los cuatro cuadros de las escenas 02 y 03 y en los cuadros 1 y 4 de la escena 01. En esa escena, el cuadro 2 no tiene desplazamiento vertical medido (0,00 px) y el cuadro 3 tiene el signo invertido en ambos ejes. En las 350 posiciones de las siete escenas de entrenamiento con el patrón recuperado, la mediana de la razón entre el desplazamiento medido y el nominal es de 0,78, 0,84, 0,89 y 0,90 para los cuadros 1 a 4. El _notebook_ no calcula ese desglose por escena ni esa razón, que se obtienen de `eje_y_registros.csv` filtrando por escena.

Las escenas y cuadros en que el patrón no se recupera coinciden con el defecto de captura que detectó después el registro entre pares de cuadros (`../desplazamiento_pares`). En ellos, los cuadros 2 y 3 quedaron casi duplicados porque cada cuadro se leía antes de que terminara su render (Anexos E.9 y E.10 del informe).

## Limitaciones

El análisis se apoya en el signo y no en la magnitud. La atenuación medida no se analizó y podría deberse al método de registro, porque la referencia promediada en bloques de 2x2 no equivale a un muestreo puntual. Tampoco verifica el signo con que el TAA de Godot aplica sus fases.

## Ejecución

En Google Colab, sin GPU, con `dataset.zip` en `MyDrive/TT2/Capturas Godot TT/`. La primera celda copia y descomprime el _dataset_ en el disco de la sesión, y los dos CSV se guardan en `MyDrive/TT2/`. El registro de las 2.012 imágenes tardó unos 6 minutos.
