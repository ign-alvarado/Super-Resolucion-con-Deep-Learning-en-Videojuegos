# Contraste automático de la planilla de entrenamiento

`verificar_planillas.py` compara, época por época, la planilla transcrita a mano (`2_entrenamiento/historial/metricas_entrenamiento.xlsx`) con las fuentes originales del entrenamiento (Sección 6.3.5 del informe del trabajo de título):

- la salida de la celda de entrenamiento guardada en cada _notebook_ (v1 a v4, en `2_entrenamiento/notebooks/`);
- el historial CSV que guardó el propio _notebook_ (v3 y v4, en `2_entrenamiento/historial/`).

Cada valor se compara con los decimales de la fuente menos precisa. Las épocas que no quedaron en el _notebook_ se informan como "no disponibles", no como error. Ocurre en las sesiones de Colab anteriores a una reanudación, porque Colab solo guarda la salida de la última sesión.

## Uso

Local, sin GPU:

```
python verificar_planillas.py
```

Las rutas de entrada están fijas respecto de la raíz del repositorio (`RAIZ_REPO`, al inicio del _script_).

## Salida

- Un resumen por fuente en la consola.
- `verificacion_planillas.csv`, con una fila por época y fuente, en la misma carpeta que el _script_. El archivo incluido corresponde a la ejecución cuyos resultados se informan en el trabajo de título.

## Resultado

- 363 contrastes con 0 diferencias.
- Cobertura completa en la v3 y la v4, cuyos historiales cubren todas las épocas. En la v1 y la v2, la salida guardada en los _notebooks_ cubre 30 de sus 137 épocas, y las otras 107 dependen de la transcripción.
- La primera ejecución del _script_ detectó un error de transcripción en la pérdida de una época del control de la v3 (época 25), que se corrigió en la planilla.

## Requisitos

Python 3.9 o superior, `pandas` y `openpyxl`.
