# Super-Resolución con Deep Learning en Videojuegos
**Evolución arquitectónica y validación experimental mediante acumulación temporal de cuadros**

Repositorio del trabajo de título. Escuela de Informática, Universidad Tecnológica Metropolitana (UTEM, Chile).

- **Autor:** Ignacio Alvarado Toledo
- **Profesor guía:** Carlos Muñoz Soto
- **Modalidad:** Investigación aplicada
- **Año:** 2026

## Resumen

El trabajo evalúa experimentalmente la hipótesis H1, formulada en la primera parte del trabajo de título:

> La fusión de cuatro cuadros consecutivos con desplazamiento sub-píxel mediante secuencias de Halton produce una mejora cuantitativamente significativa en la fidelidad espacial del cuadro reconstruido, medida en PSNR y SSIM, respecto al SR de un solo cuadro, bajo condiciones controladas y reproducibles.

Para contrastarla se compararon dos variantes de la red de super-resolución ESPCN, que amplían imágenes de 540p a 1080p. El control recibe un solo cuadro, y el prototipo, cuatro cuadros de la misma escena, cada uno capturado con un desplazamiento menor que un píxel (_jitter_) y concatenados antes de la primera capa (fusión temprana). Ambas se entrenaron con un _dataset_ propio, renderizado en Godot Engine 4.7.1, y se evaluaron sobre tres escenas no usadas en el entrenamiento, frente al antialiasing temporal (TAA) nativo del motor y a una interpolación bicúbica.

Las referencias a secciones, tablas y anexos remiten al informe del trabajo de título.

## Ejecuciones de entrenamiento

Cada variante se entrenó con cuatro configuraciones, que suman ocho entrenamientos:

| Ejecución | Configuración | Rol |
| --- | --- | --- |
| v1 | 10.000 muestras por época, paciencia de 10 épocas | Principal y preespecificada, única configuración fijada antes de conocer resultados. Comprometida por el defecto de la tasa de aprendizaje |
| v2 | 20.000 muestras por época, paciencia de 12 épocas | Sensibilidad, afectada por el mismo defecto |
| v3 | Configuración de v1 con el mecanismo de reducción de la tasa de aprendizaje corregido | Sensibilidad. Repetida con tres semillas, da la mejor estimación disponible |
| v4 | Configuración de v2 con el mecanismo corregido | Sensibilidad |

En v1 y v2, el mecanismo de reducción de la tasa de aprendizaje se configuró por error en modo de minimización, aunque monitoreaba el PSNR, que se maximiza. La v3 y la v4 lo corrigen (Sección 6.3.3 del informe).

Los análisis a posteriori del Anexo E suman dieciocho entrenamientos más, todos con la configuración de la v3 y las semillas 42, 43 y 44. Dos de ellos repiten ambas variantes, uno sin rotación en el aumento de datos y otro con el aumento de datos planificado, y los otros dos entrenan solo una red cada uno, la de doce canales con cuatro copias del cuadro 1 y el control con degradación sintética.

## Resultados principales

Como el defecto de la tasa de aprendizaje impuso a cada variante un calendario distinto, la v1 quedó comprometida, y la lectura principal se apoya en la mejor estimación disponible. Esta estimación, definida a posteriori con las métricas de evaluación ya conocidas, repite la configuración de la v3 con las semillas 42, 43 y 44, y no reemplaza a la v1 ni modifica la clasificación de H1.

| Estimación | Diferencia de PSNR (IC 95 %) | Diferencia de SSIM (IC 95 %) | Clasificación |
| --- | --- | --- | --- |
| Mejor estimación disponible (configuración de la v3, tres semillas; a posteriori) | +0,58 dB [-0,17; +1,34], p = 0,080 | +0,0065 [-0,0007; +0,0137], p = 0,061 | Inconcluyente |
| v1 (preespecificada y comprometida) | +0,42 dB [-0,13; +0,97], p = 0,081 | +0,0042 [-0,0025; +0,0109], p = 0,115 | Inconcluyente |

Diferencias de cuatro cuadros menos un cuadro, con la escena como unidad (n = 3) y prueba _t_ pareada bilateral.

El resultado es inconcluyente en las dos métricas y no confirma ni refuta la hipótesis. Declarar comprometida la v1 cambia la jerarquía de la evidencia, pero no el veredicto (Secciones 7.3.2 y 8.2). Como H1 no fijó una mejora mínima relevante en dB, con tres escenas la evidencia en contra era inalcanzable. Si los intervalos se leen a posteriori frente a una convención ilustrativa de 0,25 dB, ninguno permite afirmar una mejora relevante. Detectarla con una potencia del 80 % exige entre 14 y 54 escenas según se emplee la dispersión observada o su cota conservadora (Tabla 32, Secciones 7.1.4 y 8.5), así que conviene planificar con la cota conservadora y reestimar la dispersión en las primeras capturas. Con el número de escenas alcanzado, el experimento cumple la función de un estudio piloto, que estima el efecto con su incertidumbre y dimensiona un experimento confirmatorio (Sección 8.2).

La diferencia conserva signo positivo en las doce combinaciones de escena y ejecución (PSNR y SSIM; medias de +0,42 a +0,73 dB), en las tres semillas con rotación (+0,55 a +0,60 dB; desviación estándar de 0,028 dB) y en las vistas adicionales válidas (Anexo E.14). Esas combinaciones reiteran las mismas tres escenas, por lo que no amplían la muestra ni alteran el carácter inconcluyente del contraste. Solo sin rotación en el aumento de datos la diferencia cambió de signo, de -0,46 a +0,83 dB según la semilla.

La ESPCN de un cuadro rinde en PSNR al nivel de la interpolación bicúbica (de -0,03 a +0,01 dB en promedio), así que la ventaja medida es, en la práctica, una ventaja de la fusión sobre la interpolación. El experimento no permite pronunciarse frente a un modelo de un cuadro que la supere (Sección 7.5.2).

Para explicar esa igualdad se entrenaron a posteriori dos controles. Con entradas desenfocadas y submuestreadas, la red de un cuadro superó por +0,82 dB a la bicúbica calculada sobre esas mismas entradas, mientras que con capturas reales quedó a su nivel. Ese resultado respalda que la igualdad se deba al tipo de entrada y no a la red (Anexo E.13). Una red de doce canales con cuatro copias del cuadro 1 quedó bajo el control, de modo que el 54 % de parámetros adicionales de la variante de cuatro cuadros no explica su ventaja (Anexo E.12).

En la escena de evaluación 01 y en 57 de las 500 posiciones de entrenamiento, los cuadros 2 y 3 de la ráfaga quedaron casi duplicados porque cada cuadro se leía antes de que terminara su render. Ese defecto de captura actúa en contra de la fusión. Con la escena 01 recapturada, su ventaja aumentó entre 0,16 y 0,19 dB, en un análisis no comparable que no modifica la clasificación de H1 (Anexos E.9 y E.10). La lista de posiciones afectadas está en `dataset/posiciones_con_defecto_de_captura.csv`.

A la vista, la fusión atenúa el escalonamiento de los contornos, pero introduce un halo en los bordes entre colores saturados y un desplazamiento de color en el interior de esas caras (Sección 7.5.4). Las grillas siguientes corresponden a la ejecución v1 (Anexo C). Muestran el escalonamiento de los contornos con uno y con cuatro cuadros en la esfera rocosa de la escena 02 (región 04) y en las esferas verde y azul de la escena 03 (región 09), donde se ve también el contorno que agrega la fusión. El halo no proviene de cómo se redujo el _ground truth_. Al reducirlo en valores lineales en lugar de sRGB, la ventaja media pasa de +0,81 a +0,88 dB en la escena 03 (+0,08 dB sin redondeo previo). En las regiones del halo cambia de +0,68 a +0,71 dB en la 08 (+0,03 dB) y de -0,39 a -0,38 dB en la 09 (+0,02 dB) (`3_evaluacion/gt_lineal/`, Anexo E.15).

![Región 04, esfera rocosa de la escena de evaluación 02](3_evaluacion/regiones/r04_esfera_rocosa/grillas/grilla_A_04.png)

En cada grilla, la celda 1 es el _ground truth_, la 2 la ESPCN de un cuadro, la 3 la ESPCN de cuatro cuadros, la 4 el cuadro 1 ampliado por interpolación bicúbica y la 5 la captura con TAA ampliada por bicúbica.

![Región 09, esferas verde y azul de la escena de evaluación 03](3_evaluacion/regiones/r09_esferas_verde_azul/grillas/grilla_A_09.png)

En una Tesla T4 y con precisión de 32 bits, la fusión eleva un 26 % el tiempo de la red (de 11,12 a 14,04 ms por cuadro) y un 54 % el número de operaciones. A 60 cuadros por segundo, esos tiempos ocupan el 67 % y el 84 % de los 16,67 ms del cuadro, y con la copia de la entrada la variante de cuatro cuadros lo excede (17,66 ms) (Sección 7.6).

## Limitaciones principales

La principal limitación es el tamaño de la muestra, de tres escenas de evaluación con una posición de cámara cada una. Es el mínimo del rango planificado y, con él, H1 no podía refutarse. Las vistas adicionales muestran además que la ventaja varía con el encuadre tanto o más que entre escenas.

La v1 quedó comprometida, y tanto la v2 como la v3 y la mejor estimación disponible se definieron después de conocer métricas del conjunto de evaluación. El defecto de captura afecta a la escena de evaluación 01 y a 57 posiciones de entrenamiento que, por falta de tiempo, no se recapturaron ni se usaron para reentrenar. Además, la validación que decide la detención usa recortes de las mismas imágenes de entrenamiento, no escenas separadas como preveía el diseño.

La ventaja de la fusión se midió frente a un modelo de un cuadro que no supera a la interpolación bicúbica. El TAA es solo una cota inferior de lo que puede producir el motor, y su PSNR varió entre 0,45 y 0,52 dB entre capturas repetidas. Como las escenas son cuasi-estáticas, los resultados no se extienden a contenido en movimiento ni a otras formas de combinar cuadros. PSNR y SSIM miden fidelidad espacial, por lo que la atenuación del escalonamiento y el halo solo se constatan a la vista, y las regiones de interés se definieron después de inspeccionar las reconstrucciones.

La lista completa está en la Sección 8.5 del informe.

## Problemas conocidos

- **Defecto de captura en el _dataset_ publicado.** El _dataset_ conserva el defecto descrito en los resultados: en la escena de evaluación 01 y en 57 posiciones de entrenamiento de las escenas 02, 03 y 06, los cuadros 2 y 3 son casi idénticos. `dataset/posiciones_con_defecto_de_captura.csv` las lista con la regla que las identifica y marca aparte un caso aislado de la escena 09 que cumple la misma regla. Quien reutilice el _dataset_ puede excluirlas con ese archivo.
- **Límites de la reproducción exacta.** La v1 y la v2 no fijaron una semilla aleatoria, y la secuencia de aumento de datos del control de la v4 no puede reproducirse exactamente tras su reanudación (Sección 6.2.2 del informe).
- **Registros de entrenamiento de la v1 y la v2.** De sus 137 épocas, 30 tienen como fuente la salida que conserva cada _notebook_ y se contrastaron automáticamente con `metricas_entrenamiento.xlsx`. Las otras 107 provienen solo de la transcripción manual, porque no se conservó otro registro de esas sesiones.

## Estructura del repositorio

La estructura sigue el orden del trabajo, desde la captura de datos hasta el entrenamiento y la evaluación.

```
repositorio/
├── README.md
├── LICENSE                      licencia MIT del material propio
├── ATRIBUCIONES.md              avisos de derechos y licencias del contenido de terceros
├── requirements.txt             dependencias de software
│
├── 1_captura/                   construcción y verificación del dataset (Capítulo 5)
│   ├── proyecto_godot_captura/  sistema de captura en Godot 4.7.1 (capture_rig/) y script
│   │                            de captura original (version_original/)
│   ├── posiciones_camara.xlsx   posiciones de cámara por escena
│   ├── capturas_exploratorias/  capturas de la selección de escenas, por categoría,
│   │                            incluida la escena descartada CSG
│   ├── scripts/                 procesamiento de resoluciones, verificación del dataset,
│   │                            análisis del glow, fidelidad de los cuadros de la ráfaga,
│   │                            sentido del jitter, desplazamiento entre pares de cuadros
│   │                            y lista de posiciones con el defecto de captura
│   └── resultados/              salidas de la verificación y del análisis del glow
│
├── 2_entrenamiento/             implementación y entrenamiento (Capítulo 6 y Anexo E)
│   ├── notebooks/               pruebas iniciales, ejecuciones v1 a v4, análisis sin y con
│   │                            rotación y controles con cuatro copias y con degradación
│   ├── checkpoints/             modelos de los veintiséis entrenamientos y estados de reanudación
│   ├── historial/               PSNR de validación y error de entrenamiento por época
│   └── scripts/                 inspección de checkpoints, contraste de las planillas y
│                                verificación de la rotación
│
├── 3_evaluacion/                evaluación experimental (Capítulo 7 y Anexo E)
│   ├── referencias/             ground truth, TAA y bicúbico a 1080p de cada escena
│   ├── resultados/              métricas, reconstrucciones y comparativas por ejecución
│   ├── regiones/                recortes, métricas y grillas de las nueve regiones
│   ├── resultados_estadisticos/ salidas del contraste de H1 y del análisis de potencia
│   ├── costo_inferencia/        medición del costo de inferencia
│   ├── orientaciones/           evaluación en las ocho orientaciones del aumento de datos
│   ├── verificacion/            verificación de métricas y análisis complementarios
│   ├── error_con_signo/         error medio con signo por canal
│   ├── recaptura/               causa del defecto de captura y recaptura de la evaluación
│   ├── vistas_adicionales/      sensibilidad al encuadre, con dos vistas nuevas por escena
│   ├── gt_lineal/               ground truth reducido en valores lineales
│   └── scripts/                 análisis estadístico, comparador de regiones y grillas
│
├── dataset/                     descripción y licencia del dataset y lista de posiciones con el
│                                defecto de captura (las imágenes se descargan aparte)
│
└── licencias/                   copias archivadas de las licencias de los motores candidatos
                                 (Sección 5.2 y Anexo A.1)
```

Cada _script_ y cada grupo de _notebooks_ de análisis a posteriori se ubica en una carpeta propia, junto a un README (`README_<nombre>.md`) con su propósito, uso y limitaciones; las pruebas iniciales y las ejecuciones v1 a v4 se documentan en el encabezado de cada _notebook_. La correspondencia entre cada artefacto y las secciones del informe está en la Tabla D1 del Anexo D.

En `historial/`, las ejecuciones v1 y v2 se registran en la planilla `metricas_entrenamiento.xlsx`, y las ejecuciones v3 y v4 y los análisis del Anexo E, en un archivo CSV por entrenamiento.

## Requisitos

| Componente | Entorno |
| --- | --- |
| Captura del _dataset_ | Godot Engine 4.7.1 (no una versión posterior), en Windows, con Direct3D 12 y la GPU integrada de un AMD Ryzen 5 5600GT |
| Recaptura y vistas adicionales | Godot Engine 4.7.1 con Vulkan, en una GPU GTX 1050 |
| Entrenamiento, evaluación por escena y costo de inferencia | Google Colab con GPU (NVIDIA Tesla T4), Python 3.13.15, PyTorch 2.11.0 (CUDA 12.8; CUDA 13.0 en la variante de cuatro cuadros de la v4 y en los Anexos E.3 y E.4) |
| Análisis a posteriori de los Anexos E.10, E.12, E.13 y E.14 | Google Colab con Tesla T4, PyTorch 2.14.1 compilado para CUDA 13.0 |
| Comparador de regiones y demás _scripts_ locales | Python 3 con las dependencias de `requirements.txt` |

```
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cu128
```

Las versiones de cada entorno están en la Tabla D2 del informe y en los comentarios de `requirements.txt`.

## Reproducción

### 1. Dataset

Descargue `dataset.zip` según `dataset/README_dataset.md`, o vuelva a generarlo:

1. Descargue las demos de Godot de la publicación [4.7-6ad6167](https://github.com/godotengine/godot-demo-projects/releases/tag/4.7-6ad6167).
2. Ejecute la captura con el sistema de `1_captura/proyecto_godot_captura/capture_rig/` en Godot 4.7.1, según `1_captura/proyecto_godot_captura/README_capture_rig.md`. El _dataset_ publicado se capturó con el _script_ original, que se conserva en `version_original/` y lee cada cuadro tras una sola iteración del bucle principal. El _script_ de `capture_rig/` tiene esa espera corregida. Las imágenes se guardan en `C:\Capturas Godot`, carpeta que en este trabajo se renombró como `Capturas Godot TT` al subirla a Google Drive.
3. Genere las copias a 1080p con `1_captura/scripts/procesar_resoluciones/procesar_resoluciones.py`.
4. Verifique el resultado con `1_captura/scripts/validar_dataset/validar_dataset.py` y el desplazamiento de cada ráfaga con `1_captura/scripts/desplazamiento_pares/`, donde `posiciones_con_defecto.py` genera la lista de posiciones con el defecto de captura.

### 2. Entrenamiento

1. Suba `dataset.zip` a Google Drive, en `MyDrive/TT2/Capturas Godot TT/dataset.zip`.
2. Abra el _notebook_ de la ejecución en Colab, conecte un entorno con GPU y ejecute las celdas en orden. Los de la v4 incluyen el mecanismo de la tasa de aprendizaje corregido y la precarga de los datos en memoria, y los de `notebooks/con_rotacion/` producen la mejor estimación disponible.
3. Los _checkpoints_ se guardan en `MyDrive/TT2/`. Si la sesión de Colab se interrumpe, el entrenamiento puede reanudarse desde el estado guardado.

La reproducción exacta tiene dos límites. La v1 y la v2 no fijaron una semilla aleatoria, y la secuencia de aumento de datos del control de la v4 no puede reproducirse exactamente tras su reanudación (Sección 6.2.2 del informe).

### 3. Evaluación

1. La última celda de cada _notebook_ de entrenamiento evalúa el modelo sobre las tres escenas de evaluación (PSNR, SSIM y MAE frente al _ground truth_), junto con la referencia con TAA y la referencia bicúbica, y puede repetirse desde el _checkpoint_ sin volver a entrenar.
2. El contraste de H1 de las cuatro ejecuciones y el análisis de potencia los calcula `3_evaluacion/scripts/analisis_estadistico/analisis_estadistico.py`, que contiene los valores de evaluación. La mejor estimación disponible la calcula `TT2_MF_CONROT_S44.ipynb`, en `2_entrenamiento/notebooks/con_rotacion/`.
3. Las nueve regiones de interés se miden con `3_evaluacion/scripts/comparador_regiones/comparador_regiones.py --batch`, y sus grillas se componen con `3_evaluacion/scripts/combinar_parches/combinar_parches.py`.
4. `TT2_VERIFICACION.ipynb` recalcula en Colab, desde los modelos guardados, los valores publicados y varios análisis del Anexo E.
5. Las demás carpetas de `3_evaluacion/` (costo de inferencia, orientaciones, error con signo, recaptura, vistas adicionales y _ground truth_ lineal) contienen su _notebook_ o _script_ y un README con los archivos que necesita.

## Convenciones de nombres

- Los archivos de la ejecución principal llevan el sufijo `_v1` (por ejemplo, `checkpoint_espcn_1frame_v1.pt`), o `_V1` en los _notebooks_ de `2_entrenamiento/notebooks/v1/` (`TT2_MF_V1.ipynb` y `TT2_SF_V1.ipynb`), mientras que dentro de esos _notebooks_ las rutas y los archivos guardados en Google Drive conservan los nombres originales sin sufijo.
- `1frame` designa la variante de un cuadro y `4frame`, la de cuatro cuadros.
- Los archivos de los análisis a posteriori llevan `sinrot`, `conrot`, `copias` o `degr` y el sufijo de su semilla (`_s42`, `_s43`, `_s44`). En el análisis sin rotación, los de la semilla 42 no llevan sufijo.

## Cómo citar

```
Alvarado Toledo, I. (2026). Super-resolución con deep learning en videojuegos: Evolución
arquitectónica y validación experimental mediante acumulación temporal de cuadros
[Trabajo de título, Universidad Tecnológica Metropolitana]. https://github.com/ign-alvarado/Super-Resolucion-con-Deep-Learning-en-Videojuegos
```

## Licencia

El repositorio reúne material propio y material de terceros, con licencias distintas.

| Material | Licencia | Dónde se detalla |
| --- | --- | --- |
| Código, _notebooks_, documentación y resultados propios | MIT | `LICENSE` |
| Imágenes renderizadas a partir de las demos de Godot: el _dataset_, las capturas exploratorias, las referencias, las reconstrucciones, los recortes, las grillas, las vistas adicionales y los _ground truth_ lineales | MIT del repositorio de demostraciones, con su aviso de derechos | `ATRIBUCIONES.md` y `dataset/README_dataset.md` |
| Logo de Godot Engine, visible en las capturas de las demos Decals, 3D Lights and Shadows y Material Testers, y usado como ícono y como textura del contenido de ejemplo en el proyecto de captura | Creative Commons Atribución 4.0 Internacional (CC BY 4.0) | `ATRIBUCIONES.md` |
| Mapa zdm2 de Cube 2: Sauerbraten, visible en las capturas de la demo Global Illumination | Creative Commons Atribución 4.0 (CC BY 4.0) | `ATRIBUCIONES.md` |
| Modelos tree low-poly y Lowpoly lamp, visibles en las capturas de la demo Truck Town | Creative Commons Atribución 4.0 (CC BY 4.0) | `ATRIBUCIONES.md` |
| Modelo Dutch Ship Medium, visible en las capturas de la demo 3D Antialiasing e incluido en `1_captura/proyecto_godot_captura/capture_rig/polyhaven/` | Dedicación al dominio público (CC0) | `ATRIBUCIONES.md` y `README_capture_rig.md` |
| Copias archivadas de los términos de Unity, Unreal Engine y Godot Engine (`licencias/`) | Conservan los derechos de sus titulares y se incluyen solo como registro de la versión consultada | `licencias/README_licencias.md` |

El repositorio no redistribuye los proyectos de las demos, que se obtienen de la publicación indicada en la sección de reproducción. La licencia MIT de `LICENSE` cubre solo el material propio. El contenido de terceros conserva su licencia original.
