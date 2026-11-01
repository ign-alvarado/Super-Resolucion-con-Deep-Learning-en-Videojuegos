#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Inspecciona los checkpoints de PyTorch (.pt o .pth) de una carpeta y resume su
contenido, sin necesidad de tener PyTorch instalado.

Para cada checkpoint informa:
  * los valores escalares guardados (época, mejor PSNR, contadores);
  * la arquitectura inferida a partir de la forma de los pesos, el número de
    parámetros, una huella SHA-256 de los pesos y la presencia de valores
    NaN o infinitos;
  * el estado del optimizador: tasa de aprendizaje y número de pasos, del
    que se deducen los pasos por época;
  * el estado del mecanismo de reducción de la tasa de aprendizaje
    (ReduceLROnPlateau), incluido su parámetro mode;
  * avisos sobre combinaciones inconsistentes, como un mecanismo en modo
    'min' que monitorea un PSNR.
Al final, muestra una tabla comparativa ordenada por mejor PSNR.

Los archivos se leen con un deserializador restringido que solo acepta un
conjunto conocido de clases de torch, numpy y collections. Así se evita
ejecutar el código arbitrario que un archivo pickle podría contener. Se
admite el formato comprimido que usa torch.save desde la versión 1.6 de
PyTorch; el formato anterior no está soportado.

Requisitos: Python 3.8 o superior y numpy.

Uso:
    python analizar_checkpoints.py                   # analiza los .pt de la carpeta del script
    python analizar_checkpoints.py --dir RUTA        # analiza otra carpeta
    python analizar_checkpoints.py --pesos           # agrega estadísticas por tensor de pesos
    python analizar_checkpoints.py --csv r.csv --json r.json   # exporta el resumen
"""

import argparse
import collections
import csv
import hashlib
import json
import pickle
import sys
import zipfile
from decimal import Decimal
from pathlib import Path

try:
    import numpy as np
except ImportError:
    sys.exit("Falta numpy. Instálalo con:  pip install numpy")


# --------------------------------------------------------------------------
# Lectura segura de checkpoints, sin PyTorch
# --------------------------------------------------------------------------
# Un archivo .pt es un zip que contiene un pickle (data.pkl) con la estructura
# del objeto guardado y, por separado, los bytes de cada tensor (data/<clave>).
# El deserializador de este módulo reconstruye esa estructura usando arreglos
# de numpy en lugar de tensores de PyTorch.
class Tensor:
    """
    Sustituto mínimo de torch.Tensor: guarda los datos como arreglo de numpy
    junto con su forma, tipo, dispositivo de origen y si requería gradiente.
    """

    def __init__(self, arr, shape, dtype, device, requires_grad=False):
        self.arr = arr
        self.shape = tuple(shape)
        self.dtype = dtype
        self.device = device
        self.requires_grad = requires_grad

    def __repr__(self):
        return f"Tensor(shape={self.shape}, dtype={self.dtype}, device={self.device})"


# Correspondencia entre los tipos de almacenamiento de PyTorch y los de numpy.
# bfloat16 no existe en numpy: se lee como uint16 y se convierte a float32 en
# _rebuild_tensor_v2.
_STORAGE_DTYPES = {
    "FloatStorage": np.float32, "DoubleStorage": np.float64,
    "HalfStorage": np.float16, "LongStorage": np.int64,
    "IntStorage": np.int32, "ShortStorage": np.int16,
    "CharStorage": np.int8, "ByteStorage": np.uint8,
    "BoolStorage": np.bool_, "BFloat16Storage": np.uint16,  # se convierte luego
}


def _rebuild_tensor_v2(storage, offset, size, stride,
                       requires_grad=False, backward_hooks=None, metadata=None):
    """
    Reemplazo de la función homónima de PyTorch: arma un tensor a partir de su
    almacenamiento lineal, el desplazamiento inicial, la forma y los pasos
    (strides) de cada dimensión.
    """
    arr, dtype_name, device = storage
    size = tuple(size)
    if len(size) == 0:
        data = np.array(arr[offset]).reshape(())
    elif 0 in size:
        data = np.empty(size, dtype=arr.dtype)
    else:
        # as_strided crea una vista con la forma y los pasos del tensor
        # original; np.array la copia para que sea independiente del buffer.
        data = np.array(np.lib.stride_tricks.as_strided(
            arr[offset:], shape=size,
            strides=[s * arr.itemsize for s in stride]))
    # bfloat16 conserva los 16 bits superiores de un float32: desplazarlos 16
    # posiciones a la izquierda reconstruye el valor en float32.
    if dtype_name == "BFloat16Storage":
        data = (data.astype(np.uint32) << 16).view(np.float32)
        dtype_name = "bfloat16"
    return Tensor(data, size, str(data.dtype), device, bool(requires_grad))


def _rebuild_parameter(data, requires_grad=False, backward_hooks=None, *a):
    """Reemplazo de la reconstrucción de torch.nn.Parameter: conserva el tensor y su bandera de gradiente."""
    data.requires_grad = bool(requires_grad)
    return data


def _np_scalar(dtype, raw):
    """Reconstruye un escalar de numpy a partir de su tipo y sus bytes."""
    return np.frombuffer(raw, dtype=dtype)[0]


# Únicas clases y funciones que el deserializador acepta, cada una asociada a
# su reemplazo seguro. Cualquier otra referencia del archivo produce un error.
_SAFE_GLOBALS = {
    ("collections", "OrderedDict"): collections.OrderedDict,
    ("collections", "defaultdict"): collections.defaultdict,
    ("torch._utils", "_rebuild_tensor_v2"): _rebuild_tensor_v2,
    ("torch._utils", "_rebuild_parameter"): _rebuild_parameter,
    ("torch", "Size"): tuple,
    ("torch", "device"): lambda *a: str(a[0]) if a else "cpu",
    ("numpy", "dtype"): np.dtype,
    ("numpy.core.multiarray", "scalar"): _np_scalar,
    ("numpy._core.multiarray", "scalar"): _np_scalar,
}


class _SafeUnpickler(pickle.Unpickler):
    """
    Deserializador restringido: resuelve las clases solo a través de
    _SAFE_GLOBALS y lee los datos de cada tensor desde el zip del checkpoint.
    """

    def __init__(self, fileobj, zf, prefix):
        super().__init__(fileobj)
        self._zf, self._prefix, self._cache = zf, prefix, {}

    def find_class(self, module, name):
        # Se invoca por cada clase referenciada en el pickle.
        if module == "torch" and name in _STORAGE_DTYPES:
            return name  # el nombre del tipo basta para elegir el dtype en persistent_load
        try:
            return _SAFE_GLOBALS[(module, name)]
        except KeyError:
            raise pickle.UnpicklingError(
                f"Clase no permitida en modo seguro: {module}.{name}")

    def persistent_load(self, pid):
        # Se invoca por cada almacenamiento de tensor. Sus bytes se leen del
        # zip una sola vez y se guardan en caché, porque varios tensores
        # pueden compartir el mismo almacenamiento.
        _, storage_type, key, location, _numel = pid
        name = storage_type if isinstance(storage_type, str) else getattr(
            storage_type, "__name__", str(storage_type))
        if key not in self._cache:
            raw = self._zf.read(f"{self._prefix}/data/{key}")
            self._cache[key] = np.frombuffer(raw, dtype=_STORAGE_DTYPES[name])
        return (self._cache[key], name, location)


def cargar_checkpoint(path):
    """
    Carga un checkpoint en formato zip y devuelve una tupla con el objeto
    reconstruido y un diccionario con metadatos del archivo (versión del
    formato, orden de bytes e identificador de serialización).
    """
    if not zipfile.is_zipfile(path):
        raise ValueError("No es un .pt en formato zip (¿formato antiguo de torch?).")
    with zipfile.ZipFile(path) as zf:
        pkl = next((n for n in zf.namelist() if n.endswith("data.pkl")), None)
        if pkl is None:
            raise ValueError("No se encontró data.pkl dentro del archivo.")
        # Todos los archivos internos cuelgan de una carpeta raíz cuyo nombre
        # depende de cómo se guardó el checkpoint; se toma la de data.pkl.
        prefix = pkl.rsplit("/", 1)[0]

        def _leer(nombre):
            # Lee un archivo de texto interno del zip, o None si no existe.
            try:
                return zf.read(f"{prefix}/{nombre}").decode(errors="replace").strip()
            except KeyError:
                return None

        extra = {
            "formato_zip_version": _leer("version"),
            "byteorder": _leer("byteorder"),
            "serialization_id": _leer(".data/serialization_id"),
        }
        with zf.open(pkl) as f:
            obj = _SafeUnpickler(f, zf, prefix).load()
    return obj, extra


# --------------------------------------------------------------------------
# Utilidades de análisis
# --------------------------------------------------------------------------
def es_tensor(x):
    """Indica si un valor es un tensor reconstruido por este módulo."""
    return isinstance(x, Tensor)


def buscar_state_dict(obj):
    """
    Localiza el diccionario de pesos del modelo (nombre de parámetro a
    tensor). Busca primero bajo las claves habituales y, si no las encuentra,
    comprueba si el propio objeto raíz es ese diccionario. Devuelve la clave
    usada y el diccionario, o (None, None).
    """
    if not isinstance(obj, dict):
        return None, None
    for k in ("model_state", "model_state_dict", "state_dict", "model", "net"):
        v = obj.get(k)
        if isinstance(v, dict) and v and all(es_tensor(t) for t in v.values()):
            return k, v
    if obj and all(es_tensor(t) for t in obj.values()):
        return "<raíz>", obj
    return None, None


def escalares(obj, prefijo=""):
    """
    Recorre un objeto anidado y devuelve un diccionario plano con sus valores
    simples (números, textos y booleanos), cuyas claves son la ruta de cada
    valor separada por puntos. Las listas cortas de valores simples se
    conservan como listas.
    """
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(escalares(v, f"{prefijo}{k}."))
    elif isinstance(obj, (list, tuple)):
        if len(obj) <= 8 and all(isinstance(i, (int, float, str, bool)) for i in obj):
            out[prefijo.rstrip(".")] = list(obj)
    elif isinstance(obj, (int, float, str, bool, np.generic)):
        out[prefijo.rstrip(".")] = obj.item() if isinstance(obj, np.generic) else obj
    return out


def fmt_exacto(x):
    """
    Representación decimal exacta de un float: todas las cifras del valor
    binario almacenado, sin redondeo.
    """
    return format(Decimal(float(x)), "f")


def contar_parametros(sd):
    """Número total de valores en los tensores de pesos."""
    return sum(t.arr.size for t in sd.values())


def hash_pesos(sd):
    """
    Huella SHA-256 de todos los pesos, recorridos en orden alfabético de
    nombre. Dos checkpoints con pesos idénticos producen la misma huella.
    """
    h = hashlib.sha256()
    for k in sorted(sd):
        h.update(k.encode())
        h.update(np.ascontiguousarray(sd[k].arr).tobytes())
    return h.hexdigest()


def inferir_arquitectura(sd):
    """
    Describe las capas convolucionales y lineales a partir de la forma de sus
    pesos, y agrega una nota interpretativa:
      * si los canales de salida de la última capa son canales de color por
        un cuadrado perfecto (C·r²), sugiere un reordenamiento PixelShuffle
        con factor r, propio de la super-resolución;
      * si la entrada tiene un múltiplo de 3 canales mayor que 3, la
        interpreta como varios cuadros RGB apilados.
    Es una heurística basada solo en las formas, no en el código del modelo.
    """
    lineas, capas = [], []
    for k, t in sd.items():
        if k.endswith("weight") and len(t.shape) == 4:
            co, ci, kh, kw = t.shape
            lineas.append(f"{k[:-7]}: Conv2d({ci} -> {co}, kernel {kh}x{kw})")
            capas.append((ci, co))
        elif k.endswith("weight") and len(t.shape) == 2:
            lineas.append(f"{k[:-7]}: Linear({t.shape[1]} -> {t.shape[0]})")
    nota = None
    if capas:
        ci0, co_last = capas[0][0], capas[-1][1]
        for canales in (1, 3):
            r2 = co_last / canales
            r = round(r2 ** 0.5)
            if r >= 2 and r * r == r2:
                nota = (f"Última capa con {co_last} canales = {canales}·{r}² -> "
                        f"posible PixelShuffle x{r} (super-resolución, "
                        f"{canales} canal(es) de color).")
                break
        if ci0 % 3 == 0 and ci0 > 3:
            nota = (nota or "") + (f" Entrada de {ci0} canales = {ci0 // 3} frames RGB apilados.")
        elif ci0 == 3:
            nota = (nota or "") + " Entrada de 3 canales (1 frame RGB)."
    return lineas, nota


def psnr_principal(datos_escalares):
    """
    Entre los valores cuyo nombre contiene "psnr", devuelve el que contiene
    "best" o, si no hay ninguno, el primero encontrado.
    """
    cands = {k: v for k, v in datos_escalares.items()
             if "psnr" in k.lower() and isinstance(v, (int, float))}
    if not cands:
        return None, None
    for k in cands:
        if "best" in k.lower():
            return k, cands[k]
    k = next(iter(cands))
    return k, cands[k]


# --------------------------------------------------------------------------
# Informe de un checkpoint
# --------------------------------------------------------------------------
def analizar(path, detalle_pesos=False):
    """
    Imprime el informe de un checkpoint y devuelve un diccionario con sus
    datos principales, que luego usan el resumen comparativo y la
    exportación a CSV o JSON.
    """
    obj, extra = cargar_checkpoint(path)
    res = {"archivo": path.name, "tamano_bytes": path.stat().st_size}
    res.update(extra)
    res["claves_raiz"] = list(obj.keys()) if isinstance(obj, dict) else type(obj).__name__

    print("=" * 88)
    print(f"ARCHIVO: {path.name}  ({path.stat().st_size:,} bytes)")
    print("=" * 88)
    print(f"Formato zip v{extra['formato_zip_version']} | byteorder: {extra['byteorder']} "
          f"| serialization_id: {extra['serialization_id']}")
    print(f"Claves de primer nivel: {res['claves_raiz']}")

    if not isinstance(obj, dict):
        print("El objeto raíz no es un dict; no hay más análisis automático.")
        return res

    # --- Valores escalares de primer nivel (época, mejor PSNR, contadores) ---
    raiz_esc = {k: v for k, v in obj.items()
                if isinstance(v, (int, float, str, bool, np.generic))}
    if raiz_esc:
        print("\n[Valores escalares]")
        for k, v in raiz_esc.items():
            v = v.item() if isinstance(v, np.generic) else v
            extra_txt = f"   (exacto: {fmt_exacto(v)})" if isinstance(v, float) else ""
            print(f"  {k}: {v!r}{extra_txt}")
    res["epoch"] = raiz_esc.get("epoch")

    # --- Pesos del modelo ----------------------------------------------------
    nombre_sd, sd = buscar_state_dict(obj)
    if sd:
        print(f"\n[Modelo]  (clave: '{nombre_sd}')")
        total = contar_parametros(sd)
        res["parametros"] = total
        res["capas"] = len(sd)
        res["sha256_pesos"] = hash_pesos(sd)
        print(f"  Tensores: {len(sd)} | Parámetros totales: {total:,} | "
              f"Device original: {next(iter(sd.values())).device}")
        arq, nota = inferir_arquitectura(sd)
        for l in arq:
            print(f"  - {l}")
        if nota:
            print(f"  * {nota.strip()}")
        print(f"  sha256 de pesos: {res['sha256_pesos'][:16]}…")
        # Un NaN o infinito en los pesos indica un entrenamiento divergente.
        hay_nan = any(not np.isfinite(t.arr).all() for t in sd.values()
                      if np.issubdtype(t.arr.dtype, np.floating))
        print(f"  NaN/Inf en pesos: {'SÍ ⚠' if hay_nan else 'no'}")
        res["nan_inf"] = hay_nan
        if detalle_pesos:
            print("  Estadísticas por tensor:")
            for k, t in sd.items():
                a = t.arr.astype(np.float64)
                print(f"    {k:22s} {str(t.shape):20s} mean={a.mean():+.4e} "
                      f"std={a.std():.4e} min={a.min():+.3e} max={a.max():+.3e} "
                      f"‖w‖₂={np.linalg.norm(a):.4f}")

    # --- Optimizador ---------------------------------------------------------
    opt = obj.get("optimizer_state") or obj.get("optimizer")
    if isinstance(opt, dict):
        print("\n[Optimizador]")
        for i, g in enumerate(opt.get("param_groups", [])):
            g = {k: v for k, v in g.items() if k != "params"}
            print(f"  grupo {i}: " + ", ".join(f"{k}={v}" for k, v in g.items()
                                                if v not in (None, False) or k in ("weight_decay",)))
            if i == 0:
                res["lr_final"] = g.get("lr")
        # Cada parámetro guarda su propio contador de pasos; en un
        # entrenamiento normal todos coinciden.
        estado = opt.get("state", {})
        pasos = {int(v["step"].arr) if es_tensor(v.get("step")) else v.get("step")
                 for v in estado.values() if isinstance(v, dict) and "step" in v}
        if pasos:
            print(f"  Pasos de optimización (step): {sorted(pasos)}")
            res["pasos_optimizador"] = max(pasos)
            # Si el número de pasos es múltiplo exacto de las épocas
            # completadas, se deduce el número de pasos por época. Se supone
            # que 'epoch' empieza en 0, como en los notebooks del TT2.
            ep = res.get("epoch")
            if isinstance(ep, int) and max(pasos) % (ep + 1) == 0:
                res["pasos_por_epoca"] = max(pasos) // (ep + 1)
                print(f"  -> {res['pasos_por_epoca']} pasos/época "
                      f"(suponiendo 'epoch' con base 0 y {ep + 1} épocas completadas)")

    # --- Mecanismo de reducción de la tasa de aprendizaje ---------------------
    sch = obj.get("scheduler_state") or obj.get("scheduler") or obj.get("lr_scheduler")
    if isinstance(sch, dict):
        print("\n[Scheduler]")
        for k, v in sch.items():
            print(f"  {k}: {v!r}")
        res["scheduler_mode"] = sch.get("mode")
        res["scheduler_best"] = sch.get("best")

    # --- PSNR -----------------------------------------------------------------
    esc = escalares({k: v for k, v in obj.items() if not es_tensor(v)
                     and k not in ("model_state", "optimizer_state", "scheduler_state")})
    clave_psnr, psnr = psnr_principal(esc)
    if psnr is not None:
        res["psnr_clave"], res["best_psnr"] = clave_psnr, float(psnr)
        print(f"\n[PSNR]  {clave_psnr} = {float(psnr)!r} dB")
        print(f"  Valor exacto (todas las cifras): {fmt_exacto(psnr)}")

    # --- Avisos de consistencia -----------------------------------------------
    avisos = []
    if sch and sch.get("mode") == "min" and psnr is not None:
        avisos.append("El scheduler usa mode='min' pero hay un PSNR (más alto = mejor). "
                      "Si se le pasó el PSNR, el LR pudo decaer sin motivo; revisa mode='max'.")
    if "epochs_sin_mejora" not in obj and psnr is not None:
        avisos.append("No hay contador 'epochs_sin_mejora': no se puede confirmar que los "
                      "pesos guardados correspondan a la época del best_psnr.")
    if sch and psnr is not None and sch.get("mode") == "max" \
            and isinstance(sch.get("best"), (int, float)) and abs(sch["best"] - psnr) > 1e-9:
        avisos.append("scheduler.best difiere de best_psnr.")
    if avisos:
        print("\n[Avisos]")
        for a in avisos:
            print(f"  ⚠ {a}")
    res["avisos"] = avisos
    print()
    return res


# --------------------------------------------------------------------------
# Resumen comparativo
# --------------------------------------------------------------------------
def resumen(resultados):
    """
    Imprime una tabla con los checkpoints ordenados de mayor a menor PSNR,
    destaca el mejor y lista los archivos que no pudieron leerse.
    """
    ok = [r for r in resultados if "error" not in r]
    con_psnr = sorted([r for r in ok if r.get("best_psnr") is not None],
                      key=lambda r: r["best_psnr"], reverse=True)
    print("=" * 88)
    print("RESUMEN COMPARATIVO (ordenado por mejor PSNR)")
    print("=" * 88)
    if con_psnr:
        w = max(len(r["archivo"]) for r in con_psnr)
        print(f"{'#':>2}  {'archivo':<{w}}  {'best_psnr (dB)':>22}  {'época':>5}  "
              f"{'LR final':>9}  {'params':>8}")
        for i, r in enumerate(con_psnr, 1):
            lr = r.get("lr_final")
            print(f"{i:>2}  {r['archivo']:<{w}}  {r['best_psnr']!r:>22}  "
                  f"{str(r.get('epoch')):>5}  "
                  f"{(f'{lr:.0e}' if isinstance(lr, float) else '-'):>9}  "
                  f"{r.get('parametros', '-'):>8}")
        mejor = con_psnr[0]
        print(f"\n>>> MEJOR PSNR: {mejor['archivo']}")
        print(f"    {mejor['best_psnr']!r} dB")
        print(f"    valor exacto: {fmt_exacto(mejor['best_psnr'])}")
        if len(con_psnr) > 1:
            dif = con_psnr[0]["best_psnr"] - con_psnr[-1]["best_psnr"]
            print(f"    ventaja sobre el peor ({con_psnr[-1]['archivo']}): {dif!r} dB")
    else:
        print("Ningún checkpoint contiene un valor de PSNR.")
    fallidos = [r for r in resultados if "error" in r]
    for r in fallidos:
        print(f"\n✗ {r['archivo']}: {r['error']}")
    print()


def exportar(resultados, csv_path=None, json_path=None):
    """
    Guarda los resultados en JSON (completo) y en CSV (columnas principales).
    En el CSV, el PSNR se escribe con todas sus cifras para no perder precisión.
    """
    if json_path:
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(resultados, f, indent=2, ensure_ascii=False, default=str)
        print(f"JSON guardado en: {json_path}")
    if csv_path:
        cols = ["archivo", "best_psnr", "epoch", "lr_final", "parametros",
                "pasos_optimizador", "pasos_por_epoca", "scheduler_mode",
                "scheduler_best", "sha256_pesos", "tamano_bytes"]
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for r in resultados:
                row = dict(r)
                if row.get("best_psnr") is not None:
                    row["best_psnr"] = repr(row["best_psnr"])
                w.writerow(row)
        print(f"CSV guardado en: {csv_path}")


def main():
    ap = argparse.ArgumentParser(description="Analiza checkpoints .pt de PyTorch (sin torch).")
    ap.add_argument("--dir", default=None,
                    help="Carpeta con los .pt (por defecto: la del script).")
    ap.add_argument("--pesos", action="store_true",
                    help="Muestra estadísticas por tensor de pesos.")
    ap.add_argument("--csv", help="Exporta el resumen a CSV.")
    ap.add_argument("--json", help="Exporta el resumen a JSON.")
    args = ap.parse_args()

    carpeta = Path(args.dir).resolve() if args.dir else Path(__file__).resolve().parent
    archivos = sorted(list(carpeta.glob("*.pt")) + list(carpeta.glob("*.pth")))
    if not archivos:
        sys.exit(f"No se encontraron archivos .pt/.pth en: {carpeta}")
    print(f"Carpeta: {carpeta}\nArchivos encontrados: {len(archivos)}\n")

    resultados = []
    for p in archivos:
        try:
            resultados.append(analizar(p, args.pesos))
        except Exception as e:  # un archivo ilegible se registra y no detiene el análisis
            print(f"✗ Error leyendo {p.name}: {e}\n")
            resultados.append({"archivo": p.name, "error": str(e)})

    resumen(resultados)
    exportar(resultados, args.csv, args.json)


if __name__ == "__main__":
    main()
