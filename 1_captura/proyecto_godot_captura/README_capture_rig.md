# Proyecto de captura en Godot

Proyecto de Godot Engine 4.7.1 que genera el _dataset_ del trabajo de título. En cada posición de cámara captura, de forma automática, cuatro cuadros de baja resolución con desplazamiento sub-píxel (_jitter_) y un _ground truth_ de alta resolución. En las escenas de evaluación captura además una imagen con el antialiasing temporal (TAA) del motor.

El _script_ de la cámara de `capture_rig/` corrige un error en la espera antes de leer cada cuadro de la ráfaga. El _dataset_ publicado se capturó con la versión anterior, que se conserva en `version_original/` junto con la explicación del error (`README_version_original.md`).

## 1. Qué produce

| Imagen | Resolución | Desplazamiento | Antialiasing | Se captura en |
| --- | --- | --- | --- | --- |
| `_frame1` a `_frame4` | 960×540 | Halton (2,3), distinto en cada cuadro | Ninguno | Entrenamiento y evaluación |
| `_gt` | 3840×2160 | Ninguno | Ninguno | Entrenamiento y evaluación |
| `_taa540p` | 960×540 | Sin _jitter_ manual (el TAA aplica el suyo) | TAA del motor | Solo evaluación |

Las copias a 1080p que usa la evaluación no se generan aquí, sino con `1_captura/scripts/procesar_resoluciones/procesar_resoluciones.py`.

## 2. Requisitos

- **Godot Engine 4.7.1**, la versión utilizada en el trabajo, con el método de renderizado **Forward+**.
- **Windows**, porque la carpeta de salida está fijada en `C:\Capturas Godot`.
- Para reproducir el _dataset_, los proyectos de demostración de Godot de la publicación [4.7-6ad6167](https://github.com/godotengine/godot-demo-projects/releases/tag/4.7-6ad6167).

**Interfaz gráfica.** Esta versión de Godot usa por defecto Direct3D 12 en Windows (y Metal en macOS), y recurre a Vulkan si la primera falla. La interfaz usada se informa en la primera línea de la consola al ejecutar el proyecto (por ejemplo, `D3D12 12_0 - Forward+ - Using Device ...`). Como puede influir en el renderizado, conviene registrarla en cada captura. Para fijarla, puede usarse la opción del proyecto `rendering/rendering_device/driver.windows` o ejecutar Godot con el argumento `--rendering-driver vulkan`.

El _dataset_ se capturó con Direct3D 12 en la GPU integrada de un AMD Ryzen 5 5600GT, y la recaptura y las vistas adicionales, con Vulkan en una GPU GTX 1050 (Tabla D2 del informe del trabajo de título).

## 3. Contenido del proyecto

El proyecto está en la carpeta `capture_rig/`.

| Archivo | Función |
| --- | --- |
| `capture_rig.tscn` | Escena con el sistema de captura completo y un contenido de ejemplo para probarlo |
| `camera_3d.gd` | Script de la cámara principal, con la espera de cada cuadro corregida: aplica el _jitter_, recorre las posiciones y guarda las imágenes |
| `capture_manager.gd` | Reúne las cúpulas de la escena y avanza de una a otra |
| `DomeGizmo.gd` | Define una cúpula de posiciones de cámara y la dibuja en el editor |
| `test_jitter.tscn` | Escena de prueba del desplazamiento |
| `polyhaven/` | Modelo Dutch Ship Medium de Poly Haven, en resolución 1k (4,6 px/cm) y formato glTF (`dutch_ship_medium_1k.gltf` y sus texturas), usado como contenido de ejemplo |
| `icon.svg` | Ícono del proyecto: el logo de Godot Engine que el editor asigna por defecto a los proyectos nuevos. Se usa además como textura del contenido de ejemplo de `capture_rig.tscn`, como color de la esfera y como textura metálica del cubo |
| `project.godot` | Configuración del proyecto |

Fuera de `capture_rig/`, la carpeta `version_original/` guarda el `camera_3d.gd` con que se capturó el _dataset_. Es un archivo de referencia y no forma parte del proyecto.

## 4. Estructura de la escena

```
Node3D
├── CanvasLayer                 interfaz: número de escena, botón "Comenzar captura" y monitor
├── ViewportContainerLR
│   └── ViewportLR              960×540, sin antialiasing
│       ├── CamJitter           cámara principal (camera_3d.gd), en modo frustum
│       ├── (contenido de la escena)
│       ├── Cupula1, Cupula2, … cúpulas de posiciones (DomeGizmo.gd)
│       └── CaptureManager      siempre al final (capture_manager.gd)
├── ViewportContainerTAA
│   └── ViewportTAA             960×540, con TAA
│       └── CamTAA
└── ViewportContainerGT
    └── ViewportGT              3840×2160, sin antialiasing
        └── CamGT
```

El contenido de la escena (geometría, luces y entorno) se ubica solo dentro de `ViewportLR`. No hace falta replicarlo en los otros _viewports_, porque las tres cámaras observan la misma escena, cada una desde su propio _viewport_, con su resolución y su configuración de antialiasing. En `capture_rig.tscn`, ese lugar lo ocupa el contenido de ejemplo (`CSGSphere3D` y `CSGBox3D`, que usan el logo de Godot como textura, y `dutch_ship_medium`).

Dos reglas de la jerarquía son obligatorias:

- **Las cúpulas deben estar en la raíz de `ViewportLR`.**
- **`CaptureManager` debe ser el último nodo de `ViewportLR`.** Godot prepara los nodos hermanos en el orden en que aparecen, y `CaptureManager` reúne las cúpulas al prepararse. Si estuviera antes que alguna cúpula, esa cúpula aún no estaría registrada y quedaría fuera de la captura.

## 5. Preparar una captura

1. **Importar el proyecto.** Copiar el proyecto completo de captura (`capture_rig.tscn`, los tres _scripts_ y sus recursos) al proyecto de Godot que se quiere capturar, por ejemplo una de las demos.
2. **Establecer la escena principal.** En el panel _Sistema de archivos_, hacer clic derecho sobre `capture_rig.tscn` y elegir _Establecer como escena principal_, para que la escena se ejecute al presionar F5.
3. **Agregar el contenido.** Ubicar el contenido que se quiere capturar dentro de `ViewportLR`, en lugar del contenido de ejemplo, sin moverlo por debajo de `CaptureManager`.
4. **Ubicar las cúpulas.** Para agregar una cúpula basta con copiar una existente, que debe quedar en la raíz de `ViewportLR` y antes de `CaptureManager`. Al seleccionarla, el inspector permite ajustar:
   - **`Radius`:** distancia de la cámara al centro de la cúpula. Se ajusta por inspección visual hasta que el contenido de interés ocupe una porción representativa del encuadre.
   - **`Num Positions`:** número de posiciones de cámara. Con 1, la cámara se ubica al frente del centro, a su misma altura. Con más de 1, las posiciones se reparten sobre la semiesfera en espiral de Fibonacci (sección 8.1).

   En las escenas de entrenamiento del _dataset_, la suma de las posiciones de todas las cúpulas es 50. En las de evaluación se usa una sola cúpula con una posición.
5. **Configurar la cámara principal.** Al seleccionar `CamJitter`, el inspector muestra sus opciones:
   - **`Es Escena Evaluacion`:** viene activada en `capture_rig.tscn`. Desactivada, la escena se captura como entrenamiento (cuadros con _jitter_ y _ground truth_); activada, como evaluación, con la captura con TAA además. También determina la carpeta de salida.
   - **`Frames Calentamiento Taa`:** cuadros que se renderizan antes de la captura con TAA para que el motor acumule su historial. Por defecto, 24. Solo se usa en evaluación.
   - **Referencias** (`Capture Manager`, `Cam TAA`, `Cam Gt`, `Monitor`, `Panel Escena`, `Input Escena`, `Boton Confirmar`): ya vienen asignadas en `capture_rig.tscn` y solo hay que revisarlas si se reconstruye la escena.
6. **Revisar la configuración de renderizado.** Comprobar que:
   - el TAA y el MSAA estén desactivados en `ViewportLR` y `ViewportGT`, y el TAA activado en `ViewportTAA`;
   - el efecto _glow_ (resplandor) esté desactivado en el `WorldEnvironment` del contenido, porque produce un halo más ancho a baja resolución que a alta resolución;
   - el sombreado de tasa variable (VRS) esté desactivado.

## 6. Ejecutar la captura

1. Ejecutar el proyecto con F5 o con el botón _Play_.
2. Ingresar el número de la escena en el panel y presionar **Comenzar captura**.
3. Esperar a que la aplicación se cierre sola al terminar. La consola informa cada imagen guardada, y el monitor muestra la imagen que se está capturando.

## 7. Salida

Las imágenes del _dataset_ se guardaron en `C:\Capturas Godot`, dentro de la carpeta `Entrenamiento` o `Evaluacion` según la opción `Es Escena Evaluacion`, y dentro de ella en una carpeta con el número de escena ingresado (dos dígitos) y otra por cúpula:

```
C:\Capturas Godot\
├── Entrenamiento\NN\<nombre de la cúpula>\train_escenaNN_posicionNN_frameN.png
│                                          train_escenaNN_posicionNN_gt.png
└── Evaluacion\NN\<nombre de la cúpula>\eval_escenaN_posicion_N_frameN.png
                                        eval_escenaN_posicion_N_gt.png
                                        eval_escenaN_posicion_N_taa540p.png
```

La numeración de las posiciones es continua dentro de cada escena, con independencia de la cúpula.

Después de la captura, las imágenes se procesan con los _scripts_ de `1_captura/scripts/`: primero `procesar_resoluciones/procesar_resoluciones.py`, que genera las copias a 1080p, y luego `validar_dataset/validar_dataset.py`, que verifica la completitud, el formato y la consistencia. El desplazamiento de cada ráfaga se comprueba con `desplazamiento_pares/`.

## 8. Funcionamiento interno

### 8.1 Posiciones de cámara

Cada cúpula es una semiesfera centrada en su propio nodo. Con más de una posición, cada punto se ubica girando el ángulo áureo (unos 137,5°) respecto del anterior, mientras la altura avanza de forma uniforme, de modo que las posiciones se reparten de manera pareja sobre la semiesfera, sin agruparse cerca del polo. En el editor, cada cúpula se dibuja como una esfera azul semitransparente con un punto naranjo por posición, y al ejecutar la escena ese dibujo se oculta.

### 8.2 Desplazamiento sub-píxel

El desplazamiento se aplica a la propiedad `frustum_offset` de la cámara principal, en modo de proyección _frustum_. Para el cuadro _n_ (de 1 a 4), el desplazamiento en píxeles de baja resolución es

$$o_n = \left(h_2(n) - \tfrac{1}{2},\; h_3(n) - \tfrac{1}{2}\right)$$

donde $h_b(n)$ es el inverso radical de Halton en base _b_. Se convierte a unidades de mundo multiplicándolo por el tamaño de un píxel (el tamaño del _frustum_ dividido por el alto del _viewport_), con el signo del eje horizontal invertido. Los desplazamientos son los mismos en todas las posiciones:

| Cuadro | X (px) | Y (px) |
| --- | --- | --- |
| 1 | 0,0000 | -0,1667 |
| 2 | -0,2500 | +0,1667 |
| 3 | +0,2500 | -0,3889 |
| 4 | -0,3750 | -0,0556 |

En la imagen capturada, la posición de muestreo de cada cuadro es $-o_n$, y el subcuadrante superior izquierdo del píxel queda sin muestra (Sección 5.3.3 del informe).

Las cámaras `CamTAA` y `CamGT` copian en cada posición la ubicación y la proyección de la cámara principal, con desplazamiento nulo.

### 8.3 Secuencia de captura

Al presionar **Comenzar captura**:

1. **Congelamiento.** La escena se pausa y la velocidad del tiempo del motor se reduce a 0,0001, para detener también las animaciones de los sombreadores que dependen del tiempo. La cámara principal y `CaptureManager` siguen funcionando durante la pausa.
2. **Recorrido.** El sistema recorre las cúpulas en orden y, dentro de cada una, sus posiciones. En cada posición:
   - mueve la cámara principal, la orienta hacia el centro de la cúpula y sincroniza las otras dos cámaras;
   - **en entrenamiento**, espera dos cuadros y guarda el _ground truth_;
   - **en evaluación**, renderiza los cuadros de calentamiento, guarda la captura con TAA, espera dos cuadros y guarda el _ground truth_;
   - para cada cuadro de 1 a 4, aplica el desplazamiento, espera y guarda la imagen.
3. **Cierre.** Al terminar la última cúpula, restaura la pausa y la velocidad del tiempo y cierra la aplicación.

La espera antes de leer cada cuadro de la ráfaga es la diferencia entre ambas versiones. El _script_ original esperaba una sola iteración del bucle principal (`get_tree().process_frame`), que no garantiza que la GPU haya terminado el render con el nuevo desplazamiento, y el corregido espera dos `RenderingServer.frame_post_draw`.

## 9. Limitaciones

- **Error de la versión original.** Con una sola iteración del bucle principal, los cuadros 2 y 3 de la ráfaga quedaron casi duplicados en la escena de evaluación 01 y en 57 de las 500 posiciones de entrenamiento. Una recaptura confirmó la causa y el _dataset_ no se modificó (Anexos E.9 y E.10 del informe). La explicación completa está en `version_original/README_version_original.md`.
- **Verificación del desplazamiento.** La relación de 1:1 entre el desplazamiento aplicado y el observado se verificó sobre la cámara, con `unproject_position` y contando columnas de píxeles en más de doscientos píxeles. En el _dataset_, el registro a posteriori confirmó el signo en las siete escenas de entrenamiento sin el defecto de captura, con una magnitud medida de 0,78 a 0,90 veces la nominal según el cuadro, una atenuación que no se analizó.
- **Calentamiento del TAA.** No está calibrado. El TAA de Godot ajusta su factor de mezcla por píxel y, tras 24 cuadros, conserva alrededor de un 21 % del peso del historial previo, por lo que no puede garantizarse su convergencia. Al repetir una captura, su PSNR varió unos 0,45 dB con cuadros y _ground truth_ idénticos.
- **Congelamiento.** Detiene los sombreadores animados por el tiempo, pero solo se comprobó por inspección visual que la escena quedara efectivamente quieta.
- **Ruta de salida.** Está fijada en el código (`base_dir` en `camera_3d.gd`).
- **Plataforma.** El proyecto solo se usó en Windows.

## 10. Licencias

El detalle de los avisos de derechos está en `ATRIBUCIONES.md`, en la raíz del repositorio.

- **Scripts y escena del sistema de captura:** licencia MIT del repositorio.
- **Ícono del proyecto y textura de ejemplo (`icon.svg`):** logo de Godot Engine. Copyright (c) 2017 Andrea Calabró. Se distribuye sin modificaciones bajo la licencia Creative Commons Atribución 4.0 Internacional (https://creativecommons.org/licenses/by/4.0/).
- **Modelo _Dutch Ship Medium_:** proviene de Poly Haven (https://polyhaven.com/a/dutch_ship_medium), en resolución 1k (4,6 px/cm) y formato glTF, y se distribuye bajo dedicación al dominio público (CC0). Autores: James Ray Cock, Nicolò Zubbini y Rico Cilliers. Es el mismo modelo que incluye la demo 3D Antialiasing.
