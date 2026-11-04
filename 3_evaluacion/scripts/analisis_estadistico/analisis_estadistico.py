"""
Contraste estadístico de la hipótesis H1 del TT2: ESPCN de 1 cuadro (1c)
frente a ESPCN de 4 cuadros (4c), según el plan de evaluación del TT1
(sección 5.4.4).

Unidad de análisis: la escena (n = 3). Cada escena aporta un par de valores
(1c, 4c) por métrica, y cada ejecución se analiza por separado:

  - v1: ejecución principal, con los hiperparámetros fijados antes de conocer
        resultados (20 recortes por posición, paciencia 10). Su mecanismo de
        reducción de la tasa de aprendizaje usó mode='min' en lugar de 'max'.
  - v2: sensibilidad. 40 recortes por posición y paciencia 12, con el mismo
        defecto que v1.
  - v3: sensibilidad. Hiperparámetros de v1 con el mecanismo corregido
        (mode='max').
  - v4: sensibilidad. Hiperparámetros de v2 con el mecanismo corregido.

Las ejecuciones v2, v3 y v4 no reemplazan a v1 ni se combinan con ella en una
prueba conjunta.

Por ejecución y métrica se calcula:
  1. Prueba t de Student para muestras pareadas, bilateral: prueba principal.
  2. Prueba de Wilcoxon de rangos con signo, bilateral y exacta, solo como
     referencia: con n = 3 su valor p mínimo posible es 0,25.
  3. d_z de Cohen para observaciones pareadas: media de las diferencias
     dividida por su desviación estándar. Cohen (1988, p. 48) la distingue de
     la d de muestras independientes; ambas se relacionan por
     d_z = d / sqrt(2(1 - r)) (fórmula 2.3.7), por lo que las convenciones
     0,2 / 0,5 / 0,8, definidas para d, solo se aplican a d_z de forma
     aproximada. Cohen (p. 66, nota 8) advierte además que d tiene un sesgo
     positivo en muestras pequeñas. Aquí d_z se usa solo como descriptor.
  4. Intervalos de confianza al 95 % de la diferencia media (distribución t)
     y de d_z (inversión de la distribución t no central). Son los
     intervalos que se usan para clasificar el resultado.
  5. Intervalo bootstrap percentil de d_z, solo descriptivo. Con n = 3 y
     diferencias del mismo signo, todo remuestreo válido da d_z > 0, así que
     el intervalo no puede contener el cero. Los remuestreos con desviación
     estándar nula (d_z indefinida) se descartan y se informa cuántos, junto
     con el número de valores distintos de d_z que produce el remuestreo.

Además, una sola vez (no depende de los datos observados):
  6. Potencia de la prueba t pareada bilateral (alfa = 0,05), con la
     distribución t no central: d_z mínimo detectable con una potencia del
     80 % para n = 3, 4 y 5 escenas, y potencia con n = 3 para los tamaños
     de efecto convencionales de Cohen (0,2 / 0,5 / 0,8). Es un análisis de
     sensibilidad del diseño, no una potencia "observada".

Clasificación según el criterio de tres vías del TT1 (5.4.4), con la
diferencia calculada como 4c - 1c:
  - A FAVOR: diferencia media positiva y, además, p (t) < 0,05 o intervalo
    analítico de d_z que excluye el cero.
  - EN CONTRA: intervalo analítico de d_z contenido en (-0,5; 0,5), es decir,
    un efecto pequeño con intervalo estrecho en torno a cero; o diferencia
    media negativa con p (t) < 0,05 o intervalo de d_z por debajo de cero,
    es decir, un efecto significativo a favor de la variante de 1 cuadro.
  - INCONCLUYENTE: cualquier otro caso (no significativo con intervalo amplio).

Datos: valores sin redondear del "Resumen final" de los notebooks de
evaluación. Con USAR_REDONDEADOS = True, el cálculo se repite sobre los
valores redondeados que muestran las tablas (PSNR con 2 decimales, SSIM
con 4).

Requisitos: Python 3.9 o superior, numpy y scipy.
Uso:    python analisis_estadistico.py
Salida: en la carpeta desde la que se ejecuta,
        - resultados_estadisticos.md  (copia de lo que se imprime en consola)
        - resultados_estadisticos.csv (una fila por ejecución y métrica)
        - resultados_potencia.csv     (análisis de potencia)
"""

import csv
import sys
import numpy as np
import scipy
from scipy import stats, optimize

USAR_REDONDEADOS = False   # True: usa los valores redondeados de las tablas
SEMILLA_BOOTSTRAP = 42     # semilla fija para que el bootstrap sea reproducible
N_BOOT = 10000             # número de remuestreos bootstrap
NIVEL = 0.95               # nivel de confianza de todos los intervalos
ALFA = 0.05                # nivel de significancia de la prueba t
POTENCIA_OBJETIVO = 0.80   # potencia de referencia para el d_z mínimo detectable
N_POTENCIA = (3, 4, 5)     # tamaños de muestra del análisis de potencia (TT1: 3 a 5 escenas)
DZ_CONVENCIONALES = (0.2, 0.5, 0.8)   # convenciones de Cohen (1988), definidas para d

# Etiquetas de las escenas de evaluación, en el orden de los datos.
ESCENAS = ["01 (Truck Town)", "02 (Material Testers)", "03 (Tonemapping)"]

# ---------------------------------------------------------------------------
# Datos por (métrica, ejecucion): dos listas, 1c y 4c, en el orden de escenas
# 01, 02 y 03.
# ---------------------------------------------------------------------------
CRUDOS = {
    # --- v1 (PRINCIPAL) ---
    ("PSNR", "v1"): (
        [27.76188850402832, 36.929988861083984, 35.00012969970703],   # 1c
        [27.94918441772461, 37.37908935546875, 35.62754440307617]),   # 4c
    ("SSIM", "v1"): (
        [0.8804360628128052, 0.9568690657615662, 0.9384085536003113],
        [0.8874728083610535, 0.9585064649581909, 0.9423567652702332]),

    # --- v2 (sensibilidad: hiperparámetros, scheduler original) ---
    ("PSNR", "v2"): (
        [27.711156845092773, 36.97804641723633, 35.11762237548828],
        [28.029014587402344, 37.720298767089844, 35.932743072509766]),
    ("SSIM", "v2"): (
        [0.8805015683174133, 0.957008421421051, 0.9388236403465271],
        [0.8913466334342957, 0.9616187810897827, 0.9454134702682495]),

    # --- v3 (sensibilidad: scheduler corregido, hiperparámetros de v1) ---
    ("PSNR", "v3"): (
        [27.762300491333008, 36.97209930419922, 35.070980072021484],
        [27.948055267333984, 37.693695068359375, 35.808868408203125]),
    ("SSIM", "v3"): (
        [0.8810903429985046, 0.9568730592727661, 0.9389102458953857],
        [0.8893682360649109, 0.960607647895813, 0.9448686838150024]),

    # --- v4 (sensibilidad: scheduler corregido + hiperparámetros de v2) ---
    ("PSNR", "v4"): (
        [27.629674911499023, 36.95735549926758, 35.105125427246094],
        [28.03559112548828, 37.75079345703125, 36.08087921142578]),
    ("SSIM", "v4"): (
        [0.8808824419975281, 0.957446813583374, 0.9400212168693542],
        [0.8908522725105286, 0.9614318609237671, 0.9458085894584656]),
}

# Valores redondeados: se derivan de CRUDOS, con los mismos decimales que
# muestran las tablas (PSNR 2, SSIM 4), para que ambas versiones provengan de
# una sola fuente de datos.
DECIMALES = {"PSNR": 2, "SSIM": 4}

REDONDEADOS = {
    (metrica, ejecucion): tuple([round(v, DECIMALES[metrica]) for v in serie]
                              for serie in par)
    for (metrica, ejecucion), par in CRUDOS.items()
}

DATOS = REDONDEADOS if USAR_REDONDEADOS else CRUDOS

ejecuciones = ("v1", "v2", "v3", "v4")   # v1 = principal; v2, v3, v4 = sensibilidad


# ---------------------------------------------------------------------------
# Funciones
# ---------------------------------------------------------------------------
def cohen_dz(diff):
    """d_z de Cohen: media de las diferencias dividida por su desviación estándar muestral."""
    return diff.mean() / diff.std(ddof=1)


def ic_media_t(diff, nivel=NIVEL):
    """Intervalo de confianza de la diferencia media, con la distribución t de n - 1 grados de libertad."""
    n = len(diff)
    h = stats.t.ppf(0.5 + nivel / 2, n - 1) * diff.std(ddof=1) / np.sqrt(n)
    return diff.mean() - h, diff.mean() + h


def ic_dz_no_central(diff, nivel=NIVEL):
    """
    Intervalo de confianza de d_z por inversión de la distribución t no
    central: se buscan los parámetros de no centralidad para los que el t
    observado queda en los percentiles 97,5 y 2,5, y se dividen por sqrt(n).
    Como la probabilidad acumulada decrece al aumentar el parámetro, el
    límite inferior está por debajo del t observado y el superior por encima;
    cada uno se busca ampliando un intervalo desde el t observado hacia su
    lado hasta encerrar la raíz, lo que funciona para efectos de cualquier
    signo y magnitud.
    """
    n = len(diff)
    df = n - 1
    t_obs = diff.mean() / (diff.std(ddof=1) / np.sqrt(n))
    a = 1 - nivel
    f = lambda nc, q: stats.nct.cdf(t_obs, df, nc) - q

    def raiz(q, sentido):
        paso = max(1.0, abs(t_obs))
        for _ in range(60):
            extremo = t_obs + sentido * paso
            if f(extremo, q) * f(t_obs, q) < 0:
                return optimize.brentq(f, min(t_obs, extremo), max(t_obs, extremo), args=(q,))
            paso *= 2
        raise RuntimeError("No se pudo acotar el intervalo de d_z.")

    nc_inf = raiz(1 - a / 2, -1)
    nc_sup = raiz(a / 2, +1)
    return nc_inf / np.sqrt(n), nc_sup / np.sqrt(n)


def ic_dz_bootstrap(diff, n_boot=N_BOOT, semilla=SEMILLA_BOOTSTRAP, nivel=NIVEL):
    """
    Intervalo bootstrap percentil de d_z, solo descriptivo. Remuestrea las
    diferencias con reemplazo; los remuestreos con desviación estándar nula
    se descartan. Devuelve los límites, el número de remuestreos válidos, el
    de descartados y el número de valores distintos de d_z obtenidos.
    """
    rng = np.random.default_rng(semilla)
    n = len(diff)
    vals = []
    for _ in range(n_boot):
        s = rng.choice(diff, size=n, replace=True)
        sd = s.std(ddof=1)
        if sd == 0:
            continue
        vals.append(s.mean() / sd)
    lo = np.percentile(vals, (1 - nivel) / 2 * 100)
    hi = np.percentile(vals, (1 + nivel) / 2 * 100)
    distintos = len(np.unique(np.round(vals, 9)))
    return lo, hi, len(vals), n_boot - len(vals), distintos


def potencia_t_pareada(dz, n, alfa=ALFA):
    """
    Potencia de la prueba t pareada bilateral para un d_z verdadero dado:
    probabilidad de que |t| supere el valor crítico cuando el estadístico
    sigue una t no central con n - 1 grados de libertad y parámetro de no
    centralidad d_z * sqrt(n).
    """
    gl = n - 1
    t_crit = stats.t.ppf(1 - alfa / 2, gl)
    nc = dz * np.sqrt(n)
    return 1 - stats.nct.cdf(t_crit, gl, nc) + stats.nct.cdf(-t_crit, gl, nc)


def dz_minimo_detectable(n, potencia=POTENCIA_OBJETIVO, alfa=ALFA):
    """d_z verdadero para el que la prueba t pareada bilateral alcanza la potencia indicada."""
    f = lambda dz: potencia_t_pareada(dz, n, alfa) - potencia
    sup = 0.1
    while f(sup) < 0:          # se amplía la cota superior hasta superar la potencia buscada
        sup *= 1.5
        if sup > 50:
            raise RuntimeError("No se pudo acotar el d_z mínimo detectable.")
    return optimize.brentq(f, 1e-6, sup)


def analizar_potencia():
    """Imprime el análisis de potencia y devuelve sus filas para el CSV."""
    filas = []
    print(f"\n\n{'=' * 78}\n  POTENCIA de la prueba t pareada bilateral (alfa = {ALFA})\n{'=' * 78}")
    print(f"d_z mínimo detectable con una potencia del {POTENCIA_OBJETIVO:.0%}:")
    for n in N_POTENCIA:
        dz = dz_minimo_detectable(n)
        print(f"  n = {n}: d_z = {dz:.3f}")
        filas.append({"analisis": "dz_minimo_detectable", "n": n, "alfa": ALFA,
                      "d_z": dz, "potencia": POTENCIA_OBJETIVO})
    n = N_POTENCIA[0]
    print(f"Potencia con n = {n} para los tamaños de efecto convencionales:")
    for dz in DZ_CONVENCIONALES:
        pot = potencia_t_pareada(dz, n)
        print(f"  d_z = {dz:.1f}: potencia = {pot:.1%}")
        filas.append({"analisis": "potencia", "n": n, "alfa": ALFA, "d_z": dz, "potencia": pot})
    return filas


def clasificar(p_t, ic_dz, delta_media):
    """Aplica el criterio de tres vías descrito en el encabezado."""
    lo, hi = ic_dz
    if delta_media > 0 and (p_t < 0.05 or lo > 0):
        return "A FAVOR de H1"
    if lo > -0.5 and hi < 0.5:
        return "EN CONTRA de H1"
    if delta_media < 0 and (p_t < 0.05 or hi < 0):
        return "EN CONTRA de H1 (efecto en la dirección opuesta)"
    return "INCONCLUYENTE (no significativo, IC amplio; no es refutación)"


def analizar(metrica, ejecucion, x1, x4):
    """
    Calcula todos los estadísticos de una métrica y una ejecucion, imprime el
    detalle por escena y devuelve una fila para el resumen y el CSV.
    """
    x1, x4 = np.asarray(x1, float), np.asarray(x4, float)
    diff = x4 - x1
    n = len(diff)
    dec = DECIMALES[metrica]

    t_stat, p_t = stats.ttest_rel(x4, x1)          # prueba t pareada, bilateral
    w_stat, p_w = stats.wilcoxon(x4, x1, alternative="two-sided")
    dz = cohen_dz(diff)
    ic_m = ic_media_t(diff)
    ic_d = ic_dz_no_central(diff)
    b_lo, b_hi, b_val, b_desc, b_dist = ic_dz_bootstrap(diff)
    veredicto = clasificar(p_t, ic_d, diff.mean())

    print(f"\n{'=' * 78}\n  {metrica} - ejecución {ejecucion} - 1c vs 4c - n = {n} escenas\n{'=' * 78}")
    print(f"{'Escena':<24}{'1c':>12}{'4c':>12}{'Δ (4c-1c)':>14}")
    for e, a, b, d in zip(ESCENAS, x1, x4, diff):
        print(f"{e:<24}{a:>12.{dec}f}{b:>12.{dec}f}{d:>14.4f}")
    print(f"\nMedia de Δ: {diff.mean():.4f} | DE de Δ (ddof=1): {diff.std(ddof=1):.4f}")
    print(f"t({n-1}) = {t_stat:.3f}, p bilateral = {p_t:.4f}")
    print(f"Wilcoxon bilateral exacto: W = {w_stat:.1f}, p = {p_w:.4f} (mínimo posible con n={n}: 0,25)")
    print(f"d_z = {dz:.3f}")
    print(f"IC 95 % de Δ (t):            [{ic_m[0]:.4f}, {ic_m[1]:.4f}]")
    print(f"IC 95 % de d_z (t no central): [{ic_d[0]:.3f}, {ic_d[1]:.3f}]")
    print(f"IC 95 % de d_z (bootstrap, SOLO descriptivo; semilla {SEMILLA_BOOTSTRAP}): "
          f"[{b_lo:.2f}, {b_hi:.2f}] | válidos {b_val}/{N_BOOT}, descartados {b_desc}, "
          f"valores distintos {b_dist}")
    print(f"=> {veredicto}")

    return {
        "metrica": metrica, "ejecucion": ejecucion,
        "delta_media": diff.mean(), "delta_de": diff.std(ddof=1),
        "t": t_stat, "p_t": p_t, "p_wilcoxon": p_w, "d_z": dz,
        "ic_delta_inf": ic_m[0], "ic_delta_sup": ic_m[1],
        "ic_dz_inf": ic_d[0], "ic_dz_sup": ic_d[1],
        "boot_inf": b_lo, "boot_sup": b_hi, "boot_validos": b_val, "boot_descartados": b_desc,
        "boot_valores_distintos": b_dist,
        "veredicto": veredicto,
    }


class _Duplicador:
    """Escribe lo que se imprime en la consola y, a la vez, en un archivo."""
    def __init__(self, *destinos):
        self.destinos = destinos

    def write(self, texto):
        for d in self.destinos:
            d.write(texto)

    def flush(self):
        for d in self.destinos:
            d.flush()


def main():
    """Analiza las cuatro ejecuciones en ambas métricas, imprime el resumen y guarda los archivos."""
    consola = sys.stdout
    informe = open("resultados_estadisticos.md", "w", encoding="utf-8")
    sys.stdout = _Duplicador(consola, informe)
    try:
        _ejecutar()
    finally:
        sys.stdout = consola
        informe.close()
    print("Guardado: resultados_estadisticos.md, resultados_estadisticos.csv, resultados_potencia.csv")


def _ejecutar():
    """Cuerpo del análisis; todo lo que imprime queda también en resultados_estadisticos.md."""
    print(f"numpy {np.__version__} | scipy {scipy.__version__} | "
          f"datos: {'REDONDEADOS' if USAR_REDONDEADOS else 'CRUDOS'}")
    filas = []
    for ejecucion in ejecuciones:
        for metrica in ("PSNR", "SSIM"):
            x1, x4 = DATOS[(metrica, ejecucion)]
            filas.append(analizar(metrica, ejecucion, x1, x4))

    print(f"\n\n{'=' * 118}\n  RESUMEN (n = 3 escenas; v1 principal, v2/v3/v4 sensibilidad)\n{'=' * 118}")
    print(f"{'Métrica':<9}{'Ejec.':<6}{'Δ media':>9}{'t':>8}{'p (t)':>9}{'d_z':>7}"
          f"{'IC Δ (t)':>22}{'IC d_z (t no central)':>24}   Veredicto")
    for r in filas:
        print(f"{r['metrica']:<9}{r['ejecucion']:<6}{r['delta_media']:>9.4f}{r['t']:>8.3f}{r['p_t']:>9.4f}"
              f"{r['d_z']:>7.2f}{'[%.4f, %.4f]' % (r['ic_delta_inf'], r['ic_delta_sup']):>22}"
              f"{'[%.3f, %.3f]' % (r['ic_dz_inf'], r['ic_dz_sup']):>24}   {r['veredicto']}")

    with open("resultados_estadisticos.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)

    filas_pot = analizar_potencia()
    with open("resultados_potencia.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas_pot[0].keys()))
        w.writeheader()
        w.writerows(filas_pot)
    print()


if __name__ == "__main__":
    main()