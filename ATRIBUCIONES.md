# Atribuciones y licencias de terceros

Este archivo reúne los avisos de derechos y las licencias del material de terceros que contiene o del que deriva este repositorio. El material propio se distribuye bajo la licencia MIT del archivo `LICENSE`. Una copia de este archivo se incluye dentro de `dataset.zip`.

## 1. Proyectos de demostración de Godot Engine

- **Origen:** https://github.com/godotengine/godot-demo-projects, publicación [4.7-6ad6167](https://github.com/godotengine/godot-demo-projects/releases/tag/4.7-6ad6167).
- **Licencia:** MIT.
- **Uso en este repositorio:** las imágenes son renderizados de trece de esas demos, capturados con el sistema de `1_captura/proyecto_godot_captura/`. Una decimocuarta, Constructive Solid Geometry (CSG), aparece solo en las capturas exploratorias, como escena descartada. El repositorio no redistribuye los proyectos de las demos, que se obtienen de la publicación indicada.

Según el README del repositorio de demostraciones, las demos se distribuyen bajo la licencia MIT. Tres de ellas también declaran recursos de terceros con créditos o licencias propias, que se detallan en las secciones 3 a 5.

Material derivado de las demos:

| Ubicación | Contenido |
| --- | --- |
| `dataset.zip` | Cuadros de baja resolución, _ground truth_ y capturas con TAA |
| `1_captura/capturas_exploratorias/` | Capturas de la selección de escenas |
| `1_captura/resultados/analisis_halo_bloom/` | Mapas de diferencia de una captura de prueba de la demo Tonemapping and Color Correction |
| `3_evaluacion/referencias/` | _Ground truth_, captura con TAA y cuadro 1 ampliado de las tres escenas de evaluación |
| `3_evaluacion/resultados/` | Reconstrucciones y comparativas de los modelos sobre las escenas de evaluación |
| `3_evaluacion/regiones/` | Recortes y grillas de las nueve regiones de interés |
| `3_evaluacion/orientaciones/resultados/` | Recortes de la región 08 en las ocho orientaciones |
| `3_evaluacion/vistas_adicionales/` | Las 48 capturas de las vistas adicionales y su mosaico |
| `3_evaluacion/gt_lineal/resultados/` | _Ground truth_ de las escenas de evaluación reducido en valores lineales |


Aviso de derechos y de licencia de godot-demo-projects:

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

## 2. Logo de Godot Engine

- **Titular:** Copyright (c) 2017 Andrea Calabró.
- **Licencia:** Creative Commons Atribución 4.0 Internacional (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/
- **Origen:** https://github.com/godotengine/godot (archivo `LOGO_LICENSE.txt`).

Uso en este repositorio:

| Ubicación | Forma en que aparece | Cambios |
| --- | --- | --- |
| `1_captura/proyecto_godot_captura/capture_rig/icon.svg` | Ícono por defecto del proyecto de Godot, usado además como textura del contenido de ejemplo de `capture_rig.tscn` (una esfera y un cubo) | Ninguno en el archivo; en la escena se aplica como textura sobre esos objetos |
| Capturas de las escenas de entrenamiento 05 (Decals) y 08 (3D Lights and Shadows) y de la escena de evaluación 02 (Material Testers), y las imágenes derivadas de ellas | Renderizado dentro de escenas 3D, a distintas resoluciones y en imágenes reconstruidas por los modelos | No se modificó su diseño |

El logo se usa solo como parte del contenido de las demos y como ícono del proyecto. Su presencia no implica respaldo de Godot Engine ni de su autor a este trabajo.

## 3. Mapa zdm2 (demo Global Illumination)

- **Recurso:** `zdm2.glb`, derivado del mapa "zdm2" del juego Cube 2: Sauerbraten (http://sauerbraten.org/).
- **Licencia:** Creative Commons Atribución 4.0 (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/, según el README de la demo y el archivo https://github.com/Calinou/game-maps-obj/blob/master/sauerbraten/zdm2.txt
- **Créditos que declara ese archivo:** "Thanks to I.g(, Suicizer, and friends for helping along the way. Lights by Chaseter, with edits from yours truly." El archivo no indica el nombre del autor del mapa, por lo que se reproducen sus créditos tal como figuran.
- **Conversión:** el archivo OBJ del que proviene está en el repositorio https://github.com/Calinou/game-maps-obj
- **Uso en este repositorio:** el mapa aparece renderizado en las capturas de la escena de entrenamiento 09 (Global Illumination) y en sus capturas exploratorias. No se redistribuye el archivo del mapa ni se modificó su geometría.

## 4. Modelos de la demo Truck Town

El README de la demo acredita dos modelos de terceros:

| Modelo | Autor | Origen | Licencia |
| --- | --- | --- | --- |
| tree low-poly | Ricardo Sanchez (https://sketchfab.com/380660711785) | https://sketchfab.com/3d-models/tree-low-poly-4cd243eb74c74b3ea2190ebcec0439fb | Creative Commons Atribución 4.0 (CC BY 4.0), indicada como "CC Attribution" en la página del modelo |
| Lowpoly lamp | RitiWox (https://sketchfab.com/RitiWox) | https://sketchfab.com/3d-models/lowpoly-lamp-c020f6af78f7482f8cf2ac84d05c08a5 | Creative Commons Atribución 4.0 (CC BY 4.0), indicada como "CC Attribution" en la página del modelo |

- **Texto de la licencia:** https://creativecommons.org/licenses/by/4.0/
- **Uso en este repositorio:** los modelos aparecen renderizados en las capturas de la escena de evaluación 01 (Truck Town) y en las imágenes derivadas de ella. No se redistribuyen los archivos de los modelos ni se modificó su diseño.

La demo acredita también cuatro sonidos ambientales. No se usan en este trabajo, que solo contiene imágenes.

## 5. Modelo Dutch Ship Medium

- **Autores:** James Ray Cock (modelo, texturas y limpieza), Nicolò Zubbini (modelo original) y Rico Cilliers (modelo de las velas y texturas).
- **Origen:** Poly Haven, https://polyhaven.com/a/dutch_ship_medium
- **Licencia:** dedicación al dominio público (CC0 1.0 Universal), https://creativecommons.org/publicdomain/zero/1.0/
- **Uso en este repositorio:** el modelo forma parte de la demo 3D Antialiasing y aparece renderizado en las capturas de la escena de entrenamiento 01. Además, se incluye una copia en `1_captura/proyecto_godot_captura/capture_rig/polyhaven/`, en resolución 1k y formato glTF, como contenido de ejemplo del sistema de captura.

La licencia CC0 no exige atribución, pero igual se nombra a los autores.
