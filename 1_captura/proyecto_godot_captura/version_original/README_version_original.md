# camera_3d.gd original

Esta es la versión de `camera_3d.gd` con la que se capturó **todo el dataset** (entrenamiento y evaluación). Se conserva para que la captura original sea reproducible.

`capture_rig/camera_3d.gd` es ahora la **versión corregida**, del 11 de noviembre de 2026.

## Diferencias

| | Original (esta carpeta) | Corregida (`capture_rig/`) |
|---|---|---|
| Espera antes de leer cada cuadro del viewport | Un `get_tree().process_frame` | Dos `RenderingServer.frame_post_draw`, como recomienda la documentación de `Viewport.get_texture` |
| Ejecución | Una captura por ejecución, en la carpeta configurada | Protocolo automático por escena (ver más abajo) |
| Escritura | Puede sobrescribir | Nunca escribe en `Evaluacion/` ni en `Entrenamiento/` del dataset, y no sobrescribe archivos |

En una escena de evaluación, la versión corregida hace en una sola ejecución:

1. 3 corridas de confirmación con la espera original;
2. 3 corridas de confirmación con la espera corregida;
3. la recaptura corregida.

Cada corrida deja un registro, y al final se escribe un resumen.

## Por qué se corrigió

Con una sola iteración del bucle principal no hay garantía de que la GPU haya terminado de renderizar el cuadro con el nuevo desplazamiento. En la escena de evaluación 01, la espera original produjo ráfagas con cuadros duplicados en 3 de 3 corridas, y la corregida en ninguna.

En el dataset, el defecto afecta a la escena de evaluación 01 y a 57 de las 500 posiciones de entrenamiento. Detalle en `3_evaluacion/recaptura/README_recaptura.md`.

**Archivo de referencia:** no forma parte del proyecto de Godot y no se ejecuta desde aquí.
