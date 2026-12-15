# Dataset de captura

_Dataset_ de imágenes renderizadas en Godot Engine 4.7.1 para entrenar y evaluar modelos de super-resolución que fusionan varios cuadros desplazados por _jitter_. Se construyó para el trabajo de título "Super-Resolución con Deep Learning en Videojuegos: Evolución arquitectónica y validación experimental mediante acumulación temporal de cuadros".

## Descarga

El _dataset_ se distribuye por separado del código, por su tamaño:

| Archivo | Tamaño | Enlace |
| --- | --- | --- |
| `dataset.zip` | 2.915.301.753 bytes (2,72 GiB) | https://doi.org/10.34740/kaggle/dsv/20651160 |

Descomprimido ocupa 2.922.045.742 bytes (2,72 GiB).

La misma publicación de Kaggle incluye también las imágenes de confirmación y recaptura usadas en el Anexo E.10 (`3_evaluacion/recaptura/README_recaptura.md`).

## Contenido

| Conjunto | Escenas | Posiciones de cámara | Cuadros con _jitter_ (960×540) | _Ground truth_ (3840×2160) | Captura con TAA (960×540) | Copias a 1080p | Imágenes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Entrenamiento | 10 | 500 (50 por escena) | 2.000 | 500 | - | 500 | 3.000 |
| Evaluación | 3 | 3 (1 por escena) | 12 | 3 | 3 | 6 | 24 |
| Total | 13 | 503 | 2.012 | 503 | 3 | 506 | 3.024 |

Cada posición de cámara forma un grupo de imágenes:

- cuatro cuadros de baja resolución (960×540), sin antialiasing, cada uno con un desplazamiento sub-píxel distinto de la cámara;
- un _ground truth_ a 3840×2160, sin desplazamiento ni antialiasing, que el protocolo reduce a 1080p;
- en evaluación, una captura adicional a 960×540 con el antialiasing temporal (TAA) del motor, que sirve como referencia de la técnica nativa.

## Escenas

Todas las escenas provienen del repositorio oficial de demostraciones de Godot, en su publicación [4.7-6ad6167](https://github.com/godotengine/godot-demo-projects/releases/tag/4.7-6ad6167) (commit `6ad6167`, 7 de julio de 2026). Se clasificaron en tres categorías de contenido.

| Conjunto | N.º | Demo | Categoría |
| --- | --- | --- | --- |
| Entrenamiento | 01 | 3D Antialiasing | Alta frecuencia geométrica |
| Entrenamiento | 02 | Kinematic Character 3D | Alta frecuencia geométrica |
| Entrenamiento | 03 | Soft Body Physics | Alta frecuencia geométrica |
| Entrenamiento | 04 | 3D Particles | Orgánica o caótica |
| Entrenamiento | 05 | Decals | Orgánica o caótica |
| Entrenamiento | 06 | Platformer 3D | Orgánica o caótica |
| Entrenamiento | 07 | Procedural Materials | Orgánica o caótica |
| Entrenamiento | 08 | 3D Lights and Shadows | Alto contraste |
| Entrenamiento | 09 | Global Illumination | Alto contraste |
| Entrenamiento | 10 | Variable Rate Shading (solo su geometría, con VRS desactivado) | Alto contraste |
| Evaluación | 01 | Truck Town (mapa base, sin vehículos) | Alta frecuencia geométrica |
| Evaluación | 02 | Material Testers | Orgánica o caótica |
| Evaluación | 03 | Tonemapping and Color Correction | Alto contraste |

Los conjuntos de entrenamiento y evaluación no comparten escenas.

## Estructura de carpetas

```
Capturas Godot TT/
├── Entrenamiento/
│   ├── 01/ … 10/                 ← una carpeta por escena
│   │   └── CupulaN/              ← una carpeta por cúpula de posiciones (6 a 10 por escena)
│   │       ├── train_escenaNN_posicionNN_frame1.png … _frame4.png
│   │       ├── train_escenaNN_posicionNN_gt.png
│   │       └── train_escenaNN_posicionNN_gt_1080p.png
└── Evaluacion/
    └── 01/ … 03/
        └── Cupula1/
            ├── eval_escenaN_posicion_1_frame1.png … _frame4.png
            ├── eval_escenaN_posicion_1_gt.png
            ├── eval_escenaN_posicion_1_gt_1080p.png
            ├── eval_escenaN_posicion_1_taa540p.png
            └── eval_escenaN_posicion_1_taa540p_1080p.png
```

Las posiciones se numeran de 01 a 50 dentro de cada escena de entrenamiento, con independencia de la cúpula a la que pertenecen. El archivo también incluye dos archivos de texto con la procedencia de las demos y una copia de `ATRIBUCIONES.md`, con los avisos de derechos y las licencias del contenido de terceros.

## Desplazamientos de los cuatro cuadros

Cada cuadro de una ráfaga se desplaza según la secuencia de Halton en bases 2 y 3, con la convención $o_n = (h_2(n) - 1/2,\; h_3(n) - 1/2)$, en píxeles de 540p. Los desplazamientos son los mismos en todas las posiciones y escenas, por lo que no se guardan junto a cada captura.

| Cuadro | Desplazamiento X | Desplazamiento Y |
| --- | --- | --- |
| `frame1` | 0,0000 | -0,1667 |
| `frame2` | -0,2500 | +0,1667 |
| `frame3` | +0,2500 | -0,3889 |
| `frame4` | -0,3750 | -0,0556 |

En la imagen capturada, la posición de muestreo de cada cuadro es $-o_n$, y el subcuadrante superior izquierdo de cada píxel queda sin muestra (Sección 5.3.3 del informe del trabajo de título). Toda comparación con el _ground truth_ debe hacerse en la grilla del _ground truth_, que no tiene desplazamiento, y no en la de ningún cuadro.

## Condiciones de captura

| Parámetro | Valor |
| --- | --- |
| Motor | Godot Engine 4.7.1, método de renderizado Forward+ sobre Direct3D 12 |
| Equipo | AMD Ryzen 5 5600GT, GPU integrada, sin GPU dedicada |
| _Jitter_ | Desplazamiento manual de la proyección de la cámara (`frustum_offset`), sin el TAA del motor |
| Antialiasing | Ninguno en los cuadros de baja resolución ni en el _ground truth_; TAA solo en la captura de referencia de evaluación |
| Calentamiento del TAA | 24 cuadros tras cada cambio de posición, solo en la captura con TAA |
| Efectos desactivados | _Glow_ (resplandor) en las 13 escenas; VRS en la escena de entrenamiento 10 |
| Estado de la escena | Pausada durante cada ráfaga, de modo que el único cambio previsto entre los cuatro cuadros es el desplazamiento de la cámara |
| Lectura de cada cuadro | Tras una sola iteración del bucle principal (`process_frame`), con el _script_ de `1_captura/proyecto_godot_captura/version_original/` |
| Posiciones | Distribuidas en espiral de Fibonacci sobre cúpulas centradas en puntos de interés |

## Copias a 1080p

Las imágenes con sufijo `_1080p` son derivadas, no capturas. Se generan con `1_captura/scripts/procesar_resoluciones/procesar_resoluciones.py`:

- `_gt_1080p` es la reducción del _ground truth_ por promedio exacto de bloques de 2×2 píxeles, aproximadamente equivalente a un supermuestreo de 4x;
- `_taa540p_1080p` es la ampliación de la captura con TAA por interpolación bicúbica.

La copia a 1080p del cuadro 1 (`_frame1_1080p`), usada como referencia bicúbica en la evaluación, no forma parte del _dataset_ y la genera la celda de evaluación de cada _notebook_.

## Verificación

Los 503 grupos se verificaron con `1_captura/scripts/validar_dataset/validar_dataset.py`. No se encontraron archivos faltantes, formatos o resoluciones incorrectos, ni anomalías visuales severas. La verificación detecta errores groseros, como una imagen corrupta, negra o de otra escena, pero no garantiza detectar discrepancias sutiles entre posiciones vecinas ni cuadros casi idénticos dentro de una ráfaga.

Un registro a posteriori entre los pares de cuadros de cada ráfaga (`1_captura/scripts/desplazamiento_pares/`) detectó un defecto de captura que la verificación anterior no señala. En la escena de evaluación 01 y en 57 de las 500 posiciones de entrenamiento (11,4 %), concentradas en las escenas 02, 03 y 06, los cuadros 2 y 3 se capturaron casi sin el desplazamiento relativo de la tabla anterior. La causa fue leer cada cuadro antes de que terminara su render, confirmada con una recaptura de las escenas de evaluación (Anexos E.9 y E.10 del informe). Por falta de tiempo, el _dataset_ no se modificó y las posiciones afectadas no se recapturaron, de modo que el archivo publicado conserva el defecto.

`posiciones_con_defecto_de_captura.csv`, en esta misma carpeta, lista las posiciones afectadas. Una posición se marca si la norma del desplazamiento medido entre los cuadros 2 y 3 es menor que 0,1 píxeles de 540p, frente a los 0,747 esperados. La misma regla marca la posición 429 de la escena de entrenamiento 09, un caso aislado en una escena cuyas demás posiciones siguen el patrón esperado, que el archivo identifica aparte y que no forma parte de las 57. La lista la genera `1_captura/scripts/desplazamiento_pares/posiciones_con_defecto.py`.

## Limitaciones de uso

Las imágenes no reproducen el aspecto final de las demos, porque el efecto _glow_ está desactivado, y como las escenas están pausadas durante cada ráfaga, el _dataset_ no sirve para estudiar contenido en movimiento. Los cuadros de baja resolución se capturaron sin el sesgo negativo de nivel de detalle de las texturas (_Mip Bias_), así que contienen menos detalle de textura que los de protocolos como QRISP (Mercier et al., 2023). Sus cuatro desplazamientos dejan además sin muestrear uno de los cuatro subcuadrantes de cada píxel, el superior izquierdo en la imagen.

El _ground truth_ a 1080p promedia valores de color ya codificados y posteriores al mapeo tonal, así que su equivalencia con un supermuestreo hecho en el motor es aproximada en los bordes de alto contraste. Reducido en valores lineales, difiere del publicado en 43,7 a 53,1 dB de PSNR según la escena, y la ventaja de la fusión en la escena de evaluación 03 cambia en +0,08 dB (`3_evaluacion/gt_lineal/`). La captura con TAA no es reproducible, porque al repetirla su PSNR varió entre 0,45 y 0,52 dB con cuadros y _ground truth_ idénticos, y su calentamiento no garantiza la convergencia del historial.

El conjunto de evaluación tiene solo tres escenas, una por categoría, con una posición de cámara cada una, y una de ellas, la escena 01, tiene el defecto de captura descrito en la sección anterior. Las posiciones afectadas están en `posiciones_con_defecto_de_captura.csv`, y los desplazamientos medidos de todas las ráfagas, en `pares_entrenamiento.csv` y `pares_evaluacion.csv` (`1_captura/scripts/desplazamiento_pares/`).

El detalle de todas estas condiciones se encuentra en el informe del trabajo de título.

## Licencia

El _dataset_ combina contenido de terceros y contribuciones propias. Cada parte conserva su licencia. El detalle completo está en `ATRIBUCIONES.md`, en la raíz del repositorio, y se incluye una copia dentro de `dataset.zip`.

| Parte | Titular | Licencia |
| --- | --- | --- |
| Contenido de las demos renderizado en las imágenes | Godot Engine contributors; Juan Linietsky y Ariel Manzur | MIT |
| Logo de Godot Engine, visible en las escenas de entrenamiento 05 y 08 y en la de evaluación 02 | Andrea Calabró | Creative Commons Atribución 4.0 Internacional (CC BY 4.0) |
| Mapa zdm2, visible en la escena de entrenamiento 09 (Global Illumination) | Autores del mapa de Cube 2: Sauerbraten | Creative Commons Atribución 4.0 (CC BY 4.0) |
| Modelos tree low-poly y Lowpoly lamp, visibles en la escena de evaluación 01 (Truck Town) | Ricardo Sanchez y RitiWox | Creative Commons Atribución 4.0 (CC BY 4.0) |
| Modelo Dutch Ship Medium, visible en la escena de entrenamiento 01 (3D Antialiasing) | James Ray Cock, Nicolò Zubbini y Rico Cilliers | Dedicación al dominio público (CC0 1.0) |
| Selección de escenas, posiciones de cámara, protocolo de captura y copias derivadas | Ignacio Alvarado Toledo | MIT |

### Demos de Godot

Como las imágenes son renderizados de los proyectos de demostración de Godot, se reproduce el aviso de derechos y de licencia del repositorio godot-demo-projects, no el del motor, que la licencia MIT exige conservar.

```
Copyright (c) 2014-present Godot Engine contributors.
Copyright (c) 2007-2014 Juan Linietsky, Ariel Manzur.

Permission is hereby granted, free of charge, to any person obtaining
a copy of this software and associated documentation files (the
"Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish,
distribute, sublicense, and/or sell copies of the Software, and to
permit persons to whom the Software is furnished to do so, subject to
the following conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY
CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,
TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE
SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

### Logo de Godot Engine

Las capturas de las escenas de entrenamiento 05 (Decals) y 08 (3D Lights and Shadows) y de la escena de evaluación 02 (Material Testers) muestran el logo de Godot Engine. Copyright (c) 2017 Andrea Calabró. Se distribuye bajo la licencia [Creative Commons Atribución 4.0 Internacional](https://creativecommons.org/licenses/by/4.0/). El logo aparece renderizado dentro de escenas 3D, a distintas resoluciones, y no se modificó su diseño. Su presencia no implica respaldo de Godot Engine ni de su autor a este trabajo.

### Otros recursos de terceros

Los créditos completos del mapa zdm2, de los modelos de Truck Town y del modelo Dutch Ship Medium están en `ATRIBUCIONES.md`. El _dataset_ contiene solo imágenes renderizadas y no redistribuye los archivos de esos recursos.

### Contribuciones propias

Se distribuyen bajo la licencia MIT, con el aviso:

```
Copyright (c) 2026 Ignacio Alvarado Toledo
```

## Cita

Si usa este _dataset_, cite el trabajo de título (ver la sección "Cómo citar" del README principal del repositorio).
