# Super-Resolución con Deep-Learning en Videojuegos
**Evolución arquitectónica y validación experimental mediante acumulación temporal de cuadros**

Repositorio del trabajo de título. Escuela de Informática, Universidad Tecnológica Metropolitana (UTEM, Chile).

- **Autor:** Ignacio Alvarado Toledo
- **Profesor guía:** Carlos Muñoz Soto
- **Modalidad:** Investigación aplicada
- **Año:** 2026

## Resumen

El trabajo evalúa experimentalmente la hipótesis H1, formulada en la primera parte del trabajo de título:

> La fusión de cuatro cuadros consecutivos con desplazamiento sub-píxel mediante secuencias de Halton produce una mejora cuantitativamente significativa en la fidelidad espacial del cuadro reconstruido, medida en PSNR y SSIM, respecto al SR de un solo cuadro, bajo condiciones controladas y reproducibles.

Para contrastarla se compararon dos variantes de la red de super-resolución ESPCN, que amplían imágenes de 540p a 1080p:

- **Control:** recibe un solo cuadro.
- **Prototipo:** recibe cuatro cuadros de la misma escena, cada uno capturado con un desplazamiento menor que un píxel (_jitter_), concatenados antes de la primera capa (fusión temprana).

Ambas se entrenaron con un _dataset_ propio, renderizado en Godot Engine 4.7.1, y se evaluaron sobre tres escenas no usadas en el entrenamiento, frente al antialiasing temporal (TAA) nativo del motor y a una interpolación bicúbica.

## Resultados principales

- **Contraste de H1 (ejecución principal, v1).** La ventaja estimada de la fusión es de +0,42 dB de PSNR, con un intervalo de confianza al 95 % de -0,13 a +0,97 dB (p = 0,081), y de +0,0042 en SSIM (p = 0,115). El resultado es **inconcluyente** en ambas métricas: no confirma ni refuta H1. Con tres escenas, el contraste solo alcanza una potencia del 80 % ante un efecto de d<sub>z</sub> ≈ 3,26.
- **Dirección del efecto.** La diferencia es positiva en PSNR y en SSIM en las doce combinaciones de escena y ejecución, con medias de +0,42 a +0,73 dB de PSNR según la ejecución. Una ejecución se clasifica a favor de H1 solo si lo está en ambas métricas, y ninguna lo consigue.
- **Semillas.** Con el aumento de datos planificado y la configuración de la v3, tres semillas dieron diferencias de +0,55 a +0,60 dB (desviación estándar de 0,028 dB). Sin rotación en el aumento de datos, la diferencia varió de -0,46 a +0,83 dB.
- **Control.** La ESPCN de un cuadro rinde en PSNR al nivel de la interpolación bicúbica (de -0,03 a +0,01 dB en promedio), así que la ventaja de la fusión es, en la práctica, una ventaja sobre la interpolación.
- **Efecto visual.** La fusión atenúa el escalonamiento de los contornos, pero introduce un halo en los bordes entre colores saturados y un leve desplazamiento de color en esas superficies.
- **Costo.** La fusión eleva un 26 % el tiempo de inferencia de la red en una Tesla T4 (de 11,12 a 14,04 ms por cuadro) y un 54 % el número de operaciones.

El detalle está en los Capítulos 7 y 8 del informe.

## Estructura del repositorio

La estructura sigue el orden del trabajo: captura de datos, entrenamiento y evaluación.

```
repositorio/
├── README.md
├── LICENSE                      licencia MIT del material propio
├── ATRIBUCIONES.md              avisos de derechos y licencias del contenido de terceros
├── requirements.txt             dependencias de software
│
├── 1_captura/                   construcción y verificación del dataset (Capítulo 5)
│   ├── proyecto_godot_captura/  sistema de captura en Godot 4.7.1 (carpeta capture_rig/)
│   ├── posiciones_camara.xlsx   posiciones de cámara por escena
│   ├── capturas_exploratorias/  capturas de la selección de escenas, por categoría,
│   │                            incluida la escena descartada CSG
│   ├── scripts/                 procesamiento de resoluciones, verificación del dataset,
│   │                            análisis del glow, fidelidad de los cuadros de la ráfaga
│   │                            y sentido del jitter
│   └── resultados/              reportes de la verificación y del análisis del glow
│
├── 2_entrenamiento/             implementación y entrenamiento (Capítulo 6)
│   ├── notebooks/               pruebas iniciales, ejecuciones v1 a v4 y análisis de
│   │                            sensibilidad sin rotación y con rotación
│   ├── checkpoints/             modelos de los veinte entrenamientos y estados de reanudación
│   ├── historial/               PSNR de validación y error de entrenamiento por época
│   └── scripts/                 inspección de checkpoints y verificación de la rotación
│
├── 3_evaluacion/                evaluación experimental (Capítulo 7)
│   ├── referencias/             ground truth, TAA y bicúbico a 1080p de cada escena
│   ├── resultados/              métricas, reconstrucciones y comparativas por ejecución
│   ├── regiones/                recortes, métricas y grillas de las nueve regiones
│   ├── resultados_estadisticos/ salidas del contraste de H1 y del análisis de potencia
│   ├── costo_inferencia/        medición del costo de inferencia
│   ├── orientaciones/           evaluación en las ocho orientaciones del aumento de datos
│   ├── verificacion/            verificación de métricas y análisis complementarios
│   └── scripts/                 análisis estadístico, comparador de regiones y grillas
│
└── dataset/                     descripción y licencia del dataset (las imágenes se descargan aparte)
```

Cada script se ubica en una carpeta propia, junto a un README (`README_<nombre>.md`) con su propósito, uso y limitaciones. La correspondencia entre cada artefacto y las secciones del informe está en la Tabla D1 del Anexo D.

En `historial/`, las ejecuciones v1 y v2 se registran en la planilla `metricas_entrenamiento.xlsx`, y las ejecuciones v3 y v4 y los análisis de sensibilidad, en un archivo CSV por entrenamiento.

## Ejecuciones de entrenamiento

Cada variante se entrenó con cuatro configuraciones, que suman ocho entrenamientos:

| Ejecución | Configuración | Rol |
| --- | --- | --- |
| v1 | 10.000 muestras por época, paciencia de 10 épocas | Principal: única configuración fijada antes de conocer resultados |
| v2 | 20.000 muestras por época, paciencia de 12 épocas | Sensibilidad |
| v3 | Configuración de v1 con el mecanismo de reducción de la tasa de aprendizaje corregido | Sensibilidad: réplica corregida de v1 |
| v4 | Configuración de v2 con el mecanismo corregido | Sensibilidad |

En v1 y v2, el mecanismo de reducción de la tasa de aprendizaje se configuró por error en modo de minimización, aunque monitoreaba el PSNR, que se maximiza; v3 y v4 lo corrigen (Sección 6.3.3 del informe).

Dos análisis de sensibilidad a posteriori repitieron además la configuración de la v3 con tres semillas (42, 43 y 44), uno sin rotación en el aumento de datos y otro con el aumento de datos planificado. Suman doce entrenamientos más, descritos en el Anexo E del informe.

## Requisitos

| Componente | Entorno |
| --- | --- |
| Captura | Godot Engine **4.7.1** (no una versión posterior), en Windows |
| Entrenamiento, evaluación por escena y costo de inferencia | Google Colab con GPU (NVIDIA Tesla T4), Python 3.13, PyTorch 2.11.0 |
| Comparador de regiones y demás scripts locales | Python 3 con las dependencias de `requirements.txt` |

```
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cu128
```

Las versiones de cada entorno están en la Tabla D2 del informe y en los comentarios de `requirements.txt`.

## Reproducción

### 1. Dataset

Descargue `dataset.zip` según `dataset/README_dataset.md`, o vuelva a generarlo:

1. Descargue las demos de Godot de la publicación [4.7-6ad6167](https://github.com/godotengine/godot-demo-projects/releases/tag/4.7-6ad6167).
2. Ejecute la captura con el sistema de `1_captura/proyecto_godot_captura/capture_rig/` en Godot 4.7.1, según `README_capture_rig.md`. Las imágenes se guardan en `C:\Capturas Godot`; en este trabajo, la carpeta se renombró como `Capturas Godot TT` al subirla a Google Drive. La configuración de captura se resume en `dataset/README_dataset.md`.
3. Genere las copias a 1080p con `1_captura/scripts/procesar_resoluciones/procesar_resoluciones.py`.
4. Verifique el resultado con `1_captura/scripts/validar_dataset/validar_dataset.py`.

### 2. Entrenamiento

1. Suba `dataset.zip` a Google Drive, en `MyDrive/TT2/Capturas Godot TT/dataset.zip`.
2. Abra el notebook de la ejecución en Colab, conecte un entorno con GPU y ejecute las celdas en orden. Se recomiendan como referencia los notebooks de v4, que incorporan todas las correcciones.
3. Los _checkpoints_ se guardan en `MyDrive/TT2/`. Si la sesión de Colab se interrumpe, el entrenamiento puede reanudarse desde el estado guardado.

La reproducción exacta tiene dos límites: v1 y v2 no fijaron una semilla aleatoria, y la secuencia de aumento de datos del control de la v4 no puede reproducirse tras su reanudación (Sección 6.2.2 del informe).

### 3. Evaluación

1. **Métricas por escena.** La última celda de cada notebook de entrenamiento evalúa el modelo sobre las tres escenas de evaluación (PSNR, SSIM y MAE frente al _ground truth_), junto con la referencia con TAA y la referencia bicúbica. Puede repetirse desde el _checkpoint_ sin volver a entrenar.
2. **Contraste de H1.** Ejecute `3_evaluacion/scripts/analisis_estadistico/analisis_estadistico.py`, que contiene los valores de evaluación de las cuatro ejecuciones y calcula el contraste y el análisis de potencia.
3. **Regiones de interés.** Mida las nueve regiones con `comparador_regiones.py --batch` y componga las grillas con `combinar_parches.py`, ambos en `3_evaluacion/scripts/`.
4. **Verificación y análisis complementarios.** Ejecute `TT2_VERIFICACION.ipynb` en Colab, que recalcula desde los modelos guardados los valores publicados y los análisis a posteriori del Anexo E.
5. **Otros análisis.** `TT2_CST_INF.ipynb` mide el costo de inferencia y `TT2_ORIENTACIONES.ipynb` evalúa los modelos en las ocho orientaciones del aumento de datos.

Cada uno tiene su README con los archivos que necesita.

## Convenciones de nombres

- **Sufijo de la ejecución principal.** En el repositorio, los archivos de la ejecución principal llevan el sufijo `_v1` (por ejemplo, `checkpoint_espcn_1frame_v1.pt`). Los notebooks conservan las rutas y los nombres originales de Google Drive, en los que la v1 no tiene sufijo.
- **Nombre de las variantes.** `1frame` designa la variante de un cuadro y `4frame`, la de cuatro cuadros.
- **Análisis de sensibilidad.** Los archivos llevan `sinrot` o `conrot` y el sufijo de su semilla (`_s42`, `_s43`, `_s44`). En el análisis sin rotación, los archivos de la semilla 42 no llevan sufijo.

## Limitaciones principales

- **Tamaño de la muestra.** Tres escenas de evaluación, una por categoría de contenido y con una posición de cámara cada una. Es el mínimo del rango planificado, y con él el contraste no podía respaldar la ausencia de una mejora relevante.
- **Ejecución principal con defecto.** En la v1, el mecanismo de reducción de la tasa de aprendizaje siguió calendarios distintos en cada variante.
- **Validación interna por muestra.** La validación que decide la detención usa recortes de las mismas imágenes de entrenamiento, y no escenas separadas como preveía el diseño.
- **Control al nivel de la interpolación.** La ventaja de la fusión se midió frente a un modelo de un cuadro que no supera a la interpolación bicúbica.
- **Escenas cuasi-estáticas.** Los resultados no se extienden a contenido en movimiento ni a otras formas de combinar cuadros.
- **Métricas.** PSNR y SSIM miden fidelidad espacial; la atenuación del escalonamiento y el halo solo se constatan por inspección visual.

La lista completa está en la Sección 8.5 del informe.

## Cómo citar

```
Alvarado Toledo, I. (2026). Super-resolución con deep-learning en videojuegos: Evolución
arquitectónica y validación experimental mediante acumulación temporal de cuadros
[Trabajo de título, Universidad Tecnológica Metropolitana]. https://github.com/ign-alvarado/Super-Resolucion-con-Deep-Learning-en-Videojuegos
```

## Licencia

El repositorio reúne material propio y material de terceros, con licencias distintas.

| Material | Licencia | Dónde se detalla |
| --- | --- | --- |
| Código, notebooks, documentación y resultados propios | MIT | `LICENSE` |
| Imágenes renderizadas a partir de las demos de Godot: el _dataset_, las capturas exploratorias, las referencias y las reconstrucciones | MIT del repositorio de demostraciones, con su aviso de derechos | `ATRIBUCIONES.md` y `dataset/README_dataset.md` |
| Logo de Godot Engine, visible en las capturas de las demos Decals, 3D Lights and Shadows y Material Testers, y usado como ícono y como textura del contenido de ejemplo en el proyecto de captura | Creative Commons Atribución 4.0 Internacional (CC BY 4.0) | `ATRIBUCIONES.md` |
| Mapa zdm2 de Cube 2: Sauerbraten, visible en las capturas de la demo Global Illumination | Creative Commons Atribución 4.0 (CC BY 4.0) | `ATRIBUCIONES.md` |
| Modelos tree low-poly y Lowpoly lamp, visibles en las capturas de la demo Truck Town | Creative Commons Atribución 4.0 (CC BY 4.0) | `ATRIBUCIONES.md` |
| Modelo Dutch Ship Medium, visible en las capturas de la demo 3D Antialiasing e incluido en `1_captura/proyecto_godot_captura/capture_rig/polyhaven/` | Dedicación al dominio público (CC0) | `ATRIBUCIONES.md` y `README_capture_rig.md` |

El repositorio no redistribuye los proyectos de las demos: se obtienen de la publicación indicada en la sección de reproducción. La licencia MIT de `LICENSE` cubre solo el material propio. El contenido de terceros conserva su licencia original.
