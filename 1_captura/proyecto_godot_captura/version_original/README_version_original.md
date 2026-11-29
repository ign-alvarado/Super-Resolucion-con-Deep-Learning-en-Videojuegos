# camera_3d.gd original

Esta es la versión de `camera_3d.gd` con la que se capturó **todo el _dataset_** (entrenamiento y evaluación). Se conserva para que la captura original sea reproducible. Es un archivo de referencia, que no forma parte del proyecto de Godot ni se ejecuta desde esta carpeta.

El `camera_3d.gd` de `capture_rig/` corrige un error de esta versión en la espera antes de leer cada cuadro de la ráfaga. Con él se hicieron la recaptura y las vistas adicionales de las escenas de evaluación (Anexos E.10 y E.14 del informe del trabajo de título).

## El error

Cada cuadro se obtiene leyendo el _viewport_ después de aplicar el desplazamiento sub-píxel de la cámara. Esta versión esperaba una sola iteración del bucle principal (`get_tree().process_frame`) antes de esa lectura, una espera que no garantiza que la GPU haya terminado de renderizar el cuadro con el nuevo desplazamiento. Si el render no había terminado, la lectura podía devolver un cuadro sin el nuevo desplazamiento, y dos cuadros de la ráfaga quedaban casi iguales.

La corrección espera el fin del render, con dos `RenderingServer.frame_post_draw`, antes de leer cada cuadro (Sección 5.5.1 del informe).

## Cómo se detectó y se confirmó

El error se detectó después de entrenar, con un registro entre los pares de cuadros de cada ráfaga que no pasa por el _ground truth_ (`1_captura/scripts/desplazamiento_pares`). En la escena de evaluación 01 y en 57 de las 500 posiciones de entrenamiento (11,4 %), concentradas en las escenas 02, 03 y 06, los cuadros 2 y 3 se capturaron casi sin el desplazamiento relativo esperado. La validación del _dataset_ no lo había señalado, porque busca errores groseros como imágenes negras, corruptas o de otra escena (Anexo E.9).

Para confirmar la causa, se capturó cada escena de evaluación tres veces con la espera original y tres con la corregida (Anexo E.10):

- en la escena 01, las tres capturas con la espera original salieron defectuosas y ninguna de las corregidas;
- con la espera original, el par duplicado cambió en cada captura y no coincidió con el del _dataset_, lo que concuerda con una condición de carrera entre el render y la lectura y no con un error fijo en el desplazamiento;
- con la espera corregida, las capturas salieron idénticas entre sí;
- en las escenas 02 y 03, ninguna de las dos esperas falló, de modo que el error depende de la escena, lo que concuerda con que solo aparezca cuando el render de un cuadro tarda más que una iteración del bucle principal.

Esas capturas se hicieron con Vulkan en una GPU GTX 1050, mientras que el _dataset_ se capturó con Direct3D 12 en una GPU integrada (Tabla D2 del informe).

## Efecto en el _dataset_ y en los resultados

El error entrega a la variante de cuatro cuadros menos posiciones sub-píxel distintas de las previstas, así que actúa en contra de la fusión. Con la escena 01 recapturada sin el error, la ventaja de la fusión en esa escena aumentó entre 0,16 y 0,19 dB en todas las ejecuciones, en un análisis no comparable que no modifica la clasificación de la hipótesis del trabajo.

El _dataset_ no se modificó, y las 57 posiciones de entrenamiento afectadas no se recapturaron. El detalle está en `3_evaluacion/recaptura/README_recaptura.md`.
