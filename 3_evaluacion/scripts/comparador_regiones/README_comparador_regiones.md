# Comparador de Regiones

Herramienta de escritorio para inspeccionar visualmente y medir cuantitativamente la calidad de imágenes reescaladas o reconstruidas (LR, SR, TAA, ESPCN, etc.) contra una imagen de referencia (*ground truth*). Con ella se definieron y midieron las nueve regiones de interés.

Inspirada en el flujo comparativo de **NVIDIA ICAT**: se cargan varias imágenes ("tracks") de la misma escena, se ven una junto a otra en columnas ("pilares"), y se puede navegar/hacer zoom sobre todas simultáneamente para comparar el mismo punto exacto en cada una.

---

## 1. Qué hace

- **Carga N imágenes a la vez** (2 o más), cada una en su propia columna ("pilar"), todas sincronizadas: el mismo punto de zoom y de pan se aplica a todas simultáneamente.
- **Detecta automáticamente cuál imagen es el ground truth (GT)** por convención de nombre (ver sección 4).
- **Cálculo de métricas de calidad** — PSNR, SSIM y MAE — de cada imagen contra el GT, en dos modalidades:
  - **En vivo**, mientras mueves el cuadro de selección (ver sección 5).
  - **Al capturar** (clic izquierdo), que además guarda todo a disco (ver sección 6).
- **Selector de región** (el cuadro rojo): un cuadrado de tamaño ajustable que representa el parche exacto que se comparará/capturará, sincronizado en las mismas coordenadas de imagen en todos los tracks.
- **Zoom y pan** por rueda de mouse y arrastre, todo sincronizado entre los tracks visibles.
- **Mostrar/ocultar tracks individualmente** sin afectar el cálculo de métricas (que siempre corre sobre TODOS los tracks cargados, estén visibles o no).
- **Gestión de sesión completa desde la interfaz**: cargar un nuevo set de imágenes, abrir un proyecto guardado, o guardar el actual — todo con botones en pantalla y atajos de teclado, sin volver a la consola.
- **Exportación de métricas** a `.txt`, `.csv` y (si `openpyxl` está instalado) `.xlsx` cada vez que se captura una región.
- **Modo por lotes** (`--batch`): recalcula las métricas de regiones ya definidas para todas las variantes, sin abrir la ventana (ver sección 10).

## 2. Qué NO hace

- **No alinea ni registra las imágenes entre sí.** Asume que todos los tracks ya están alineados píxel a píxel (mismo encuadre, misma resolución). Si las imágenes cargadas tienen tamaños distintos, el programa avisa por consola pero igual intenta usar las mismas coordenadas de recorte en todas — el resultado no será válido si no están alineadas.
- **No genera ni entrena modelos de super-resolución.** Es una herramienta de inspección y medición sobre imágenes ya generadas por otros procesos.
- **No define regiones de forma automática.** En el modo interactivo, cada captura corresponde a la región donde está el cuadro rojo en el momento del clic. El modo por lotes solo repite regiones que ya se capturaron antes; no elige regiones nuevas.
- **No sobrescribe capturas previas.** Cada clic crea una carpeta numerada nueva (`capturas/01`, `capturas/02`, ...); no hay forma de sobrescribir ni de eliminar una captura desde el programa.
- **No soporta formatos de imagen más allá de los que decodifica Pillow** (PNG es el uso previsto y probado; otros formatos como JPG pueden funcionar pero no están garantizados).
- **No corrige ni valida que el "GT" detectado sea semánticamente correcto** — solo busca el patrón `_gt_` o `_gt.` en el nombre de archivo; si hay ambigüedad (más de un archivo coincide) usa el primero y solo lo advierte por consola, no lo bloquea.
- **Las métricas en vivo no se guardan en ningún archivo** — son solo una guía visual mientras te mueves. Únicamente el clic izquierdo persiste resultados a disco.
- **No es multiplataforma probado.** Fue desarrollado y probado en Windows; el manejo de teclas especiales (flechas) tiene un camino específico para Windows y otro genérico para Linux/GTK, pero solo el de Windows fue verificado en uso real.

## 3. Requisitos e instalación

```bash
pip install opencv-python pillow numpy torch torchmetrics
pip install openpyxl        # opcional: habilita exportar métricas también a .xlsx
```

`torch` se ejecuta en GPU automáticamente si hay una disponible (CUDA); si no, usa CPU sin configuración adicional.

En el TT2 la herramienta se ejecutó en un equipo local con Windows, con PyTorch 2.5.1 (CUDA 12.1), torchmetrics 1.9.0, NumPy 2.4.6, Pillow 12.3.0, OpenCV 5.0.0.93 y openpyxl 3.1.5, versiones instaladas al cierre del proyecto (Tabla D2 del informe).

## 4. Cómo ejecutar

```bash
python comparador_regiones.py
python comparador_regiones.py mi_proyecto.json    # abre directamente un proyecto guardado
python comparador_regiones.py --batch             # modo por lotes (sección 10)
```

El programa abre la ventana inmediatamente, sin preguntas por consola. Si se ejecuta sin argumentos, arranca sin imágenes cargadas — se ve un mensaje central invitando a usar los botones de la barra superior.

### Detección del ground truth

Al cargar un set de imágenes, el programa busca en los nombres de archivo el patrón `_gt_` o `_gt.` (por ejemplo `escena1_gt_1080p.png`). Si:
- **No encuentra ninguno**: el programa funciona igual, pero sin cálculo de métricas (solo captura de recortes).
- **Encuentra más de uno**: usa el primero que aparece y lo advierte por consola.

## 5. Interfaz y controles

### Barra superior (botones + atajos)

| Botón en pantalla | Atajo | Acción |
|---|---|---|
| Cargar imagenes | `n` | Abre un diálogo de archivos nativo; las imágenes seleccionadas **reemplazan por completo** el set actual (las anteriores se descartan) y la vista se resetea |
| Abrir proyecto | `o` | Carga un `.json` guardado previamente con `guardar_proyecto` |
| Guardar proyecto | `s` | Guarda las rutas de las imágenes actualmente cargadas en un `.json` |

### Mouse

| Acción | Efecto |
|---|---|
| Mover el mouse | El cuadro rojo de selección sigue al cursor en tiempo real |
| Rueda del mouse | Zoom in/out, centrado en el cursor, sincronizado en todos los paneles visibles |
| Click derecho + arrastrar | Pan (desplazar la vista) |
| Ctrl + rueda | Agranda/achica el cuadro rojo de selección (mínimo 100×100 px) |
| Click izquierdo | Captura la región actual: recorta, calcula métricas y guarda a disco (ver sección 6) |

### Teclado

| Tecla | Acción |
|---|---|
| Flechas (↑ ↓ ← →) | Mueve el cuadro rojo con control fino, en pasos de 5 px |
| `1`–`9` | Muestra/oculta el track correspondiente (según orden de carga). No afecta el cálculo de métricas, que siempre usa todos los tracks cargados |
| `a` | Muestra todos los tracks |
| `r` | Resetea la vista (zoom y pan) a la imagen completa, **y** el tamaño del cuadro rojo a su valor inicial (100×100 px) |
| `q` / `Esc` | Cierra el programa |

### Zoom estilo "pilares"

Cada imagen visible ocupa una columna ("pilar") de ancho igual al de la ventana dividido por el número de tracks visibles. El ancho del recorte **siempre llena exactamente el ancho del pilar**. Verticalmente:
- Si, a esa escala, la imagen completa cabe en el alto del pilar, el sobrante se rellena con **franjas negras** (letterbox) arriba y abajo.
- Si la imagen (a esa escala) es más alta que el pilar, el excedente simplemente **se recorta** arriba/abajo — nunca se deforma la imagen.

Al hacer zoom in, el ancho visible se reduce y por lo tanto se ve progresivamente más alto de la imagen a la misma escala, hasta llenar completamente el pilar y empezar a recortar verticalmente en vez de mostrar negro.

## 6. Captura de regiones (clic izquierdo)

Al hacer clic izquierdo sobre cualquier panel:

1. Se recorta la región actual (definida por el centro del cuadro rojo y su tamaño) en **todas** las imágenes cargadas, visibles o no.
2. Se guarda cada recorte como PNG individual en una carpeta nueva: `capturas/01/`, `capturas/02/`, etc. (numeración automática, nunca sobrescribe).
3. Si hay un GT detectado, se calculan PSNR, SSIM y MAE de cada track (excepto el GT) contra el GT, usando ese mismo recorte exacto.
4. Se generan en esa misma carpeta:
   - `metricas.txt` — resumen legible.
   - `metricas.csv` — una fila por track, con coordenadas del recorte y las tres métricas.
   - `metricas.xlsx` — igual que el CSV, solo si `openpyxl` está instalado (si no, se omite sin interrumpir el programa).
5. En pantalla aparece un aviso temporal ("Captura realizada con éxito" + resumen de métricas) durante unos segundos.

## 7. Métricas en vivo

Debajo de cada imagen (excepto el GT) se muestra una línea con `PSNR | SSIM | MAE` que se actualiza automáticamente mientras mueves el cuadro rojo:

- Se recalculan a lo sumo **12 veces por segundo** (throttling), un ritmo elegido por ser el punto donde un valor que cambia se sigue percibiendo como "en vivo" sin generar carga innecesaria.
- Solo se recalculan si el cuadro realmente cambió de posición o tamaño desde el último cálculo.
- El cálculo de cada track corre **en paralelo** (un hilo por track, usando tantos núcleos como el sistema detecte disponibles vía `os.cpu_count()`), y el lanzamiento es **no bloqueante**: el programa nunca se congela esperando el resultado, aunque el cálculo tarde — el número mostrado simplemente se actualiza en cuanto está listo.
- **Importante**: estas métricas en vivo son solo una guía visual. No se escriben a ningún archivo — para eso está la captura por clic izquierdo (sección 6).

## 8. Formato del proyecto (`.json`)

```json
{
  "imagenes": [
    "C:/ruta/completa/escena1_frame1_1080p.png",
    "C:/ruta/completa/escena1_gt_1080p.png",
    "C:/ruta/completa/escena1_taa540p_1080p.png"
  ]
}
```

Solo guarda las rutas absolutas de los archivos cargados, en el orden en que fueron seleccionados. Al abrir el proyecto, si alguna ruta ya no existe, el programa lo informa y no carga nada (no falla a mitad de camino).

## 9. Estructura de salida en disco

```
capturas/
├── 01/
│   ├── escena1_frame1_1080p_recorte_512_300_100.png
│   ├── escena1_gt_1080p_recorte_512_300_100.png
│   ├── escena1_taa540p_1080p_recorte_512_300_100.png
│   ├── metricas.txt
│   ├── metricas.csv
│   └── metricas.xlsx        (si openpyxl está instalado)
├── 02/
│   └── ...
```

El sufijo `_recorte_{x0}_{y0}_{tam}` en cada PNG indica la esquina superior-izquierda del recorte y su tamaño en píxeles de la imagen original, para poder rastrear exactamente de dónde salió cada captura.

## 10. Modo por lotes (`--batch`)

Recalcula PSNR, SSIM y MAE de las regiones ya definidas para todas las variantes, sin abrir la ventana. Se usó para medir las nueve regiones con las cuatro ejecuciónes (v1 a v4) una vez disponibles, con exactamente las mismas coordenadas que se habían fijado en el modo interactivo.

### Carpeta de trabajo

El modo se ejecuta desde una carpeta de trabajo que debe contener:

```
carpeta_de_trabajo/
├── metricas_1.txt … metricas_9.txt     ← coordenadas de cada región (generadas por capturas previas)
├── 01/   ← escena 01
│   ├── eval_escena1_posicion_1_gt_1080p.png
│   ├── eval_escena1_posicion_1_frame1_1080p.png
│   ├── eval_escena1_posicion_1_taa540p_1080p.png
│   ├── sr_espcn_1frame_v1_escena01.png … sr_espcn_1frame_v4_escena01.png
│   └── sr_espcn_4frame_v1_escena01.png … sr_espcn_4frame_v4_escena01.png
├── 02/   ← escena 02 (mismos archivos con escena2 / escena02)
└── 03/   ← escena 03
```

Las coordenadas se leen del texto `x[x0:x1] y[y0:y1]` que cada archivo registra, y la escena, del nombre del archivo GT que ese archivo cita.

### Salida

Una carpeta `capturas/NN/` por región, con la misma estructura que una captura interactiva (sección 9): el recorte de cada imagen en PNG, `metricas.txt`, `metricas.csv` y, si `openpyxl` está instalado, `metricas.xlsx`. Además, se conserva una copia de `metricas.txt` con el nombre del archivo de origen (`metricas_N.txt`).

Las variantes que no existen en la carpeta de la escena se omiten con un aviso, y las que tienen un tamaño distinto al del GT se reportan como error.

### Consideraciones

- **Numeración.** Las regiones se numeran según su posición en la lista ordenada de archivos de región. Si en la carpeta existe también un `metricas.txt` sin número, queda primero en esa lista y desplaza la numeración de las demás; conviene retirarlo antes de ejecutar el modo por lotes.
- **Sufijo de la v1.** Los nombres de las variantes de la v1 llevan el sufijo `_v1`, según la convención del repositorio. Si se trabaja con los nombres originales, sin sufijo, hay que ajustar las dos entradas correspondientes de la lista `VARIANTES` del script.
- **Nombres en el repositorio.** En el repositorio, las carpetas `capturas/NN/` se renombraron según la región (`regiones/r01_follaje`, …), y sus recortes se separaron en `recortes/`, `metricas/` y `grillas/`.

## 11. Relación con las métricas del TT2

Las métricas se calculan con torchmetrics sobre valores normalizados a [0, 1] (rango de datos 1,0), con los parámetros por defecto del SSIM (ventana gaussiana de 11×11 y desviación estándar de 1,5), sobre los tres canales de color. Es la misma configuración de la celda de evaluación de los _notebooks_. Las métricas regionales se calculan sobre las reconstrucciones guardadas en PNG de 8 bits, mientras que las de escena completa se calculan en punto flotante sin cuantizar; la diferencia solo es relevante en zonas de error casi nulo, como la región 03 (cielo). Las métricas de las regiones 08 y 09 se reprodujeron exactamente en Colab con el notebook de verificación (Anexo E.5 del informe). Las métricas regionales son descriptivas: las regiones no son unidades estadísticas independientes y no intervienen en el contraste de H1.

