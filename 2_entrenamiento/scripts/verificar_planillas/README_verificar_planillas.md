# Contraste automático de la planilla de entrenamiento

`verificar_planillas.py` compara, época por época, la planilla transcrita a mano (`2_entrenamiento/historial/metricas_entrenamiento.xlsx`) con las fuentes originales del entrenamiento:

- la salida de la celda de entrenamiento guardada en cada notebook (v1 a v4, en `2_entrenamiento/notebooks/`);
- el historial CSV que guardó el propio notebook (v3 y v4, en `2_entrenamiento/historial/`).

Cada valor se compara con los decimales de la fuente menos precisa. Las épocas que no quedaron en el notebook se informan como "no disponibles", no como error. Ocurre en sesiones de Colab anteriores a una reanudación, porque Colab solo guarda la salida de la última sesión.

Responde al comentario #27 de la revisión del borrador.

## Uso

Local, sin GPU:

```
python verificar_planillas.py
```

Las rutas de entrada están fijas respecto de la raíz del repositorio (`RAIZ_REPO`, al inicio del script).

## Salida

- Un resumen por fuente en la consola.
- `verificacion_planillas.csv`, con una fila por época y fuente, en la misma carpeta que el script. El archivo incluido es el de la ejecución informada en el documento.

## Resultado informado

- 363 contrastes con 0 diferencias.
- Cobertura completa en la v3 y la v4, y parcial en la v1 y la v2.
- El contraste detectó un error de transcripción en la v3 (época 25), que se corrigió en la planilla.

## Requisitos

Python 3.9 o superior, `pandas` y `openpyxl`.
