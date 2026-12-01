"""
posiciones_con_defecto.py

Genera la lista de posiciones del dataset cuyos cuadros 2 y 3 se capturaron casi
sin el desplazamiento relativo esperado (defecto de captura, Anexos E.9 y E.10).

Regla: la norma del desplazamiento medido en el par 2-3 es menor que 0,1 píxeles
de 540p, cuando el esperado es de 0,747 píxeles (0,683 con la ganancia del
registro). Con esa regla, las 57 posiciones de entrenamiento afectadas son las de
las escenas 02, 03 y 06, con una norma mediana del par 2-3 de 0,05 píxeles y un
cociente de MAE (par 2-3 frente a la media de los otros cinco pares) de 0,33 a
0,44 según la escena (medianas), como describe el Anexo E.9. La posición 429 de la
escena 09 también cumple la regla, pero es un caso aislado en una escena cuyas
demás posiciones siguen el patrón esperado, y el recuento de 57 del informe no la
incluye. Se informa marcada, fuera del recuento, para que quien reutilice el
dataset decida si excluirla. En evaluación, la regla señala solo la escena 01.

Uso:
    python posiciones_con_defecto.py --entrenamiento pares_entrenamiento.csv \
        --evaluacion pares_evaluacion.csv --salida posiciones_con_defecto_de_captura.csv

Los CSV de entrada son los que genera TT2_DESPLAZAMIENTO_PARES.ipynb.
"""
import argparse

import numpy as np
import pandas as pd

UMBRAL_NORMA_PAR_23 = 0.1          # píxeles de 540p
ESCENAS_AFECTADAS = {"02", "03", "06"}


def resumir(df):
    df = df.copy()
    df["escena"] = df["escena"].astype(str).str.zfill(2)
    mae = df.pivot_table(index=["conjunto", "escena", "posicion"], columns="par", values="mae_sin_alinear")
    cociente = mae["2-3"] / mae.drop(columns="2-3").mean(axis=1)
    p23 = df[df["par"] == "2-3"].set_index(["conjunto", "escena", "posicion"])
    out = pd.DataFrame({
        "med_x_par_23": p23["med_x"],
        "med_y_par_23": p23["med_y"],
        "norma_par_23_px540": np.hypot(p23["med_x"], p23["med_y"]).round(4),
        "norma_esperada_px540": np.hypot(p23["esp_x"], p23["esp_y"]).round(4),
        "mae_par_23": mae["2-3"].round(4),
        "cociente_mae_23_vs_otros": cociente.round(4),
    }).reset_index()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entrenamiento", required=True)
    ap.add_argument("--evaluacion", required=True)
    ap.add_argument("--salida", default="posiciones_con_defecto_de_captura.csv")
    a = ap.parse_args()

    todo = pd.concat([resumir(pd.read_csv(a.entrenamiento, dtype={"escena": str})),
                      resumir(pd.read_csv(a.evaluacion, dtype={"escena": str}))], ignore_index=True)
    marcadas = todo[todo["norma_par_23_px540"] < UMBRAL_NORMA_PAR_23].copy()
    es_tr = marcadas["conjunto"] == "entrenamiento"
    marcadas["en_recuento_de_57"] = es_tr & marcadas["escena"].isin(ESCENAS_AFECTADAS)
    marcadas["observacion"] = np.where(
        marcadas["conjunto"] == "evaluacion", "escena de evaluación con el defecto",
        np.where(marcadas["en_recuento_de_57"], "defecto de captura",
                 "caso aislado en la escena 09: cumple la regla, fuera del recuento de 57"))
    marcadas = marcadas.sort_values(["conjunto", "escena", "posicion"])
    marcadas.to_csv(a.salida, index=False)

    n57 = int(marcadas["en_recuento_de_57"].sum())
    sel = marcadas[marcadas["en_recuento_de_57"]]
    print(f"Posiciones de entrenamiento en el recuento: {n57}")
    print("Por escena:", sel["escena"].value_counts().sort_index().to_dict())
    print("Norma mediana del par 2-3:", round(float(sel["norma_par_23_px540"].median()), 3))
    print("Cociente mediano por escena:", sel.groupby("escena")["cociente_mae_23_vs_otros"].median().round(2).to_dict())
    print("Otras filas marcadas:")
    print(marcadas[~marcadas["en_recuento_de_57"]][["conjunto", "escena", "posicion", "norma_par_23_px540",
                                                     "cociente_mae_23_vs_otros", "observacion"]].to_string(index=False))


if __name__ == "__main__":
    main()
