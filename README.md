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

- WiP

## Estructura del repositorio

La estructura sigue el orden del trabajo: captura de datos, entrenamiento y evaluación.

```
repositorio/
├── 1_captura/                  construcción y verificación del dataset
│   ├── proyecto_godot_captura/ sistema de captura en Godot 4.7.1 (carpeta capture_rig/)
│   ├── posiciones_camara.xlsx  posiciones de cámara por escena
│   ├── capturas_exploratorias/ capturas de la selección de escenas, por categoría
│   ├── scripts/                procesamiento de resoluciones, verificación, análisis del glow
│   │                           y comparación de los cuatro cuadros con el ground truth
│   └── resultados/             reportes de la verificación y del análisis del glow
│
├── 2_entrenamiento/            implementación y entrenamiento de los modelos
│   ├── notebooks/              pruebas iniciales y notebooks de las ejecuciones v1 a v4
│   ├── checkpoints/            modelos entrenados de las ocho ejecuciones y estados de reanudación
│   ├── historial/              PSNR de validación y error de entrenamiento por época
│   └── scripts/                verificación de la rotación CPU/GPU, inspección de checkpoints.
│
├── 3_evaluacion/               evaluación experimental
│   ├── verificacion/           verificación de métricas y análisis complementarios
│  		WiP
│  		...
│
├── dataset/            descripción y licencia del dataset (las imágenes se descargan aparte)
├── requirements.txt
├── LICENSE             licencia del código propio
└── ATRIBUCIONES.md     avisos de derechos y licencias del contenido de terceros
```

Cada script se ubica en una carpeta propia, junto a un README (`README_<nombre>.md`) con su propósito, uso y limitaciones.

En `historial/`, las ejecuciones v1 y v2 se registran en la planilla `metricas_entrenamiento.xlsx`, y las ejecuciones v3 y v4, en un archivo CSV por variante.

## Ejecuciones de entrenamiento

Cada variante se entrenó con cuatro configuraciones:

| Ejecución | Configuración | Rol |
| --- | --- | --- |
| v1 | 10.000 muestras por época, paciencia de 10 épocas | Principal: única configuración fijada antes de conocer resultados |
| v2 | 20.000 muestras por época, paciencia de 12 épocas | Sensibilidad |
| v3 | Configuración de v1 con el mecanismo de reducción de la tasa de aprendizaje corregido | Sensibilidad: réplica corregida de v1 |
| v4 | Configuración de v2 con el mecanismo corregido | Sensibilidad |

En v1 y v2, el mecanismo de reducción de la tasa de aprendizaje se configuró por error para minimizar el PSNR en lugar de maximizarlo; v3 y v4 lo corrigen.

## Requisitos

| Componente | Entorno |
| --- | --- |
| Captura | Godot Engine **4.7.1** (no una versión posterior), en Windows |
| Entrenamiento | Google Colab con GPU (NVIDIA Tesla T4), Python 3.13, PyTorch 2.11.0 |
| Scripts locales y herramientas | Python 3 con las dependencias de `requirements.txt` |

```
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cu128
```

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

### 3. Evaluación

- WiP

## Convenciones de nombres

- **Sufijo de la ejecución principal.** En el repositorio, los archivos de la ejecución principal llevan el sufijo `_v1` (por ejemplo, `checkpoint_espcn_1frame_v1.pt`). Los notebooks conservan las rutas y los nombres originales de Google Drive, en los que la v1 no tiene sufijo.
- **Nombre de las variantes.** `1frame` designa la variante de un cuadro y `4frame`, la de cuatro cuadros.

## Limitaciones principales

- n/a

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
