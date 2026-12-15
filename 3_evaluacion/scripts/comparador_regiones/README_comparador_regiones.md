# Comparador de regiones

`comparador_regiones.py` es una herramienta de escritorio para inspeccionar visualmente y medir la calidad de imágenes reescaladas o reconstruidas (cuadros de baja resolución ampliados, TAA y reconstrucciones de las ESPCN) frente a una imagen de referencia (_ground truth_). Con ella se definieron y midieron las nueve regiones de interés del informe del trabajo de título (Sección 7.4.1 y Anexo C).

Se inspira en ICAT (_Image Comparison & Analysis Tool_), la herramienta de NVIDIA para comparar imágenes lado a lado (NVIDIA, s. f.). Se cargan varias imágenes de la misma escena, que se muestran en columnas contiguas, y el acercamiento y el desplazamiento se aplican a todas a la vez para comparar el mismo punto en cada una.

## 1. Qué hace

- Carga dos o más imágenes a la vez, cada una en su propia columna y todas sincronizadas, con el mismo acercamiento y el mismo desplazamiento.
- Detecta el _ground truth_ por convención de nombre (sección 4).
- Calcula PSNR, SSIM y MAE de cada imagen frente al _ground truth_, en vivo mientras se mueve el cuadro de selección (sección 7) y al capturar con clic izquierdo, que además guarda todo en disco (sección 6).
- Ofrece un selector de región, un cuadro rojo de tamaño ajustable que marca el recorte que se comparará o capturará, en las mismas coordenadas de imagen en todas las columnas.
- Permite acercar y desplazar la vista con la rueda y el arrastre del mouse, sincronizados entre las columnas visibles.
- Muestra u oculta cada imagen sin afectar el cálculo de métricas, que siempre usa todas las imágenes cargadas.
- Permite cargar un nuevo conjunto de imágenes, abrir un proyecto guardado o guardar el actual desde la interfaz, con botones y atajos de teclado.
- Exporta las métricas a `.txt`, `.csv` y, si `openpyxl` está instalado, `.xlsx` cada vez que se captura una región.
- Tiene un modo por lotes (`--batch`) que recalcula las métricas de regiones ya definidas para todas las variantes, sin abrir la ventana (sección 10).

## 2. Qué no hace

El programa no alinea ni registra las imágenes entre sí, sino que supone que todas están alineadas píxel a píxel, con el mismo encuadre y la misma resolución. Si tienen tamaños distintos, avisa por consola pero usa igual las mismas coordenadas de recorte, y el resultado no es válido. Tampoco genera ni entrena modelos, porque solo inspecciona y mide imágenes generadas por otros procesos.

Las regiones no se definen automáticamente. En el modo interactivo, cada captura corresponde a la posición del cuadro rojo al hacer clic, y el modo por lotes solo repite regiones ya capturadas. Cada clic crea una carpeta numerada nueva (`capturas/01`, `capturas/02`, …), y el programa no permite sobrescribir ni eliminar una captura. Las métricas en vivo no se guardan, y solo el clic izquierdo escribe resultados en disco.

Para detectar el _ground truth_, el programa solo busca el patrón `_gt_` o `_gt.` en el nombre, sin validar que sea el correcto. Si más de un archivo coincide, usa el primero y lo advierte por consola, sin bloquear. Admite los formatos que decodifica Pillow, aunque solo PNG es el uso previsto y probado. Se desarrolló y usó en Windows, y el manejo de las flechas tiene un camino para Windows y otro genérico para Linux/GTK, de los cuales solo el primero se verificó en uso real.

## 3. Requisitos e instalación

```bash
pip install opencv-python pillow numpy torch torchmetrics
pip install openpyxl        # opcional: habilita exportar métricas también a .xlsx
```

`torch` usa la GPU automáticamente si hay una disponible (CUDA) y, si no, la CPU, sin configuración adicional.

En el trabajo, la herramienta se ejecutó en un equipo local con Windows, con PyTorch 2.5.1 (CUDA 12.1), torchmetrics 1.9.0, NumPy 2.4.6, Pillow 12.3.0, OpenCV 5.0.0.93 y openpyxl 3.1.5, versiones instaladas al cierre del proyecto (Tabla D2 del informe).

## 4. Cómo ejecutar

```bash
python comparador_regiones.py
python comparador_regiones.py mi_proyecto.json    # abre directamente un proyecto guardado
python comparador_regiones.py --batch             # modo por lotes (sección 10)
```

La ventana se abre de inmediato, sin preguntas por consola. Sin argumentos, arranca sin imágenes y muestra un mensaje que invita a usar los botones de la barra superior.

### Detección del _ground truth_

Al cargar un conjunto de imágenes, el programa busca en los nombres de archivo el patrón `_gt_` o `_gt.` (por ejemplo, `escena1_gt_1080p.png`). Si no encuentra ninguno, funciona igual, pero solo captura recortes, sin métricas. Si encuentra más de uno, usa el primero y lo advierte por consola.

## 5. Interfaz y controles

### Barra superior

| Botón | Atajo | Acción |
|---|---|---|
| Cargar imagenes | `n` | Abre un diálogo de archivos. Las imágenes elegidas reemplazan por completo el conjunto actual y la vista se restablece |
| Abrir proyecto | `o` | Carga un `.json` guardado antes con `guardar_proyecto` |
| Guardar proyecto | `s` | Guarda en un `.json` las rutas de las imágenes cargadas |

### Mouse

| Acción | Efecto |
|---|---|
| Mover el mouse | El cuadro rojo sigue al cursor |
| Rueda | Acerca o aleja la vista, centrada en el cursor y sincronizada en todas las columnas visibles |
| Clic derecho y arrastrar | Desplaza la vista |
| Ctrl + rueda | Agranda o achica el cuadro rojo (mínimo de 100×100 px) |
| Clic izquierdo | Captura la región actual: recorta, calcula métricas y guarda en disco (sección 6) |

### Teclado

| Tecla | Acción |
|---|---|
| Flechas | Mueven el cuadro rojo en pasos de 5 px |
| `1` a `9` | Muestran u ocultan la imagen correspondiente, según el orden de carga, sin afectar el cálculo de métricas |
| `a` | Muestra todas las imágenes |
| `r` | Restablece la vista a la imagen completa y el cuadro rojo a su tamaño inicial (100×100 px) |
| `q` / `Esc` | Cierra el programa |

### Columnas y acercamiento

Cada imagen visible ocupa una columna de ancho igual al de la ventana dividido por el número de imágenes visibles, y el recorte siempre llena ese ancho. Si a esa escala la imagen completa cabe en el alto de la columna, el sobrante se rellena con franjas negras arriba y abajo. Si es más alta, el exceso se recorta arriba y abajo, sin deformar nunca la imagen. Al acercar la vista, el ancho visible se reduce y se ve cada vez más alto de la imagen a la misma escala, hasta llenar la columna y empezar a recortar en vertical.

## 6. Captura de regiones (clic izquierdo)

Al hacer clic izquierdo sobre cualquier columna:

1. Se recorta la región actual, definida por el centro y el tamaño del cuadro rojo, en todas las imágenes cargadas, visibles o no.
2. Cada recorte se guarda como PNG en una carpeta nueva, `capturas/01/`, `capturas/02/`, etc., con numeración automática que nunca sobrescribe.
3. Si hay un _ground truth_ detectado, se calculan PSNR, SSIM y MAE de cada imagen frente a él, con ese mismo recorte.
4. En la misma carpeta se generan `metricas.txt` (resumen legible), `metricas.csv` (una fila por imagen, con las coordenadas del recorte y las tres métricas) y, si `openpyxl` está instalado, `metricas.xlsx`.
5. En pantalla aparece durante unos segundos un aviso con el resumen de las métricas.

## 7. Métricas en vivo

Debajo de cada imagen, salvo el _ground truth_, una línea con `PSNR | SSIM | MAE` se actualiza mientras se mueve el cuadro rojo.

- Se recalculan a lo sumo 12 veces por segundo y solo si el cuadro cambió de posición o de tamaño.
- El cálculo de cada imagen corre en paralelo, con un hilo por imagen y tantos núcleos como informe `os.cpu_count()`, y no bloquea la interfaz, que actualiza el número en cuanto está listo.
- Son solo una guía visual y no se escriben en ningún archivo.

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

Guarda solo las rutas absolutas de los archivos cargados, en el orden en que se seleccionaron. Si al abrir el proyecto alguna ruta ya no existe, el programa lo informa y no carga nada.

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

El sufijo `_recorte_{x0}_{y0}_{tam}` de cada PNG indica la esquina superior izquierda del recorte y su tamaño en píxeles de la imagen original.

## 10. Modo por lotes (`--batch`)

Recalcula PSNR, SSIM y MAE de las regiones ya definidas para todas las variantes, sin abrir la ventana. Se usó para medir las nueve regiones con las cuatro ejecuciones (v1 a v4), con las mismas coordenadas fijadas en el modo interactivo.

### Carpeta de trabajo

El modo se ejecuta desde una carpeta de trabajo con esta estructura:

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

Las coordenadas se leen del texto `x[x0:x1] y[y0:y1]` que registra cada archivo, y la escena, del nombre del archivo GT que ese archivo cita.

### Salida

Una carpeta `capturas/NN/` por región, con la misma estructura que una captura interactiva (sección 9), y una copia de `metricas.txt` con el nombre del archivo de origen (`metricas_N.txt`). Las variantes que no existen en la carpeta de la escena se omiten con un aviso, y las de tamaño distinto al del GT se informan como error.

### Consideraciones

Las regiones se numeran según su posición en la lista ordenada de archivos de región. Si en la carpeta existe también un `metricas.txt` sin número, queda primero en esa lista y desplaza la numeración, así que conviene retirarlo antes de ejecutar el modo por lotes.

Los nombres de las variantes de la v1 llevan el sufijo `_v1`, según la convención del repositorio. Para trabajar con los nombres originales, sin sufijo, hay que ajustar las dos entradas correspondientes de la lista `VARIANTES` del _script_. Además, en el repositorio las carpetas `capturas/NN/` se renombraron según la región (`regiones/r01_follaje`, …), y sus archivos se separaron en `recortes/`, `metricas/` y `grillas/`. Los archivos `metricas_1` a `metricas_9` (`.csv`, `.txt` y `.xlsx`) de `3_evaluacion/regiones/*/metricas/` conservan en su columna `track` los nombres previos al renombrado (`sr_espcn_1frame_escena0N.png` y `sr_espcn_4frame_escena0N.png`).

## 11. Relación con las métricas del informe

Las métricas se calculan con torchmetrics y con la misma configuración de la celda de evaluación de los _notebooks_. Usan valores normalizados a [0, 1] (rango de datos 1,0), los tres canales de color y los parámetros por defecto del SSIM (ventana gaussiana de 11×11 y desviación estándar de 1,5). Las métricas regionales se calculan sobre las reconstrucciones guardadas en PNG de 8 bits, y las de escena completa, en punto flotante sin cuantizar, una diferencia que solo importa en zonas de error casi nulo, como la región 03 (cielo).

Las métricas de las regiones 08 y 09 se reprodujeron exactamente en Colab con el _notebook_ de verificación (Anexo E.5 del informe).

Las regiones se eligieron después de inspeccionar las reconstrucciones, para examinar por separado zonas con mejoras y con regresiones. Por eso el análisis regional es exploratorio y descriptivo. Las regiones no son unidades estadísticas independientes, la 08 y la 09 se superponen en cerca del 23 % y ninguna interviene en el contraste de H1 (la hipótesis del trabajo, según la cual fusionar cuatro cuadros con _jitter_ mejora la fidelidad espacial frente a un solo cuadro).
