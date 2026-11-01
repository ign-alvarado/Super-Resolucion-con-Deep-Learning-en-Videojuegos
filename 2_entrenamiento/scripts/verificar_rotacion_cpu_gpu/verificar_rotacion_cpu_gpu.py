"""
Verifica que rotar un parche en 90° con torchvision produce exactamente el
mismo resultado en CPU (sobre una imagen PIL) que en GPU (sobre un tensor
CUDA).

En la ejecución de cuatro cuadros v4, el aumento de datos se trasladó de la CPU
a la GPU. Esta prueba comprueba que ese cambio no altera los parches de
entrenamiento. Se usa un parche de ruido aleatorio porque es el caso más
exigente: cualquier interpolación o suavizado introducido por una de las dos
rutas aparecería como diferencia entre píxeles vecinos.

El resultado esperado es una diferencia máxima de 0,0, porque una rotación en
múltiplos de 90° de un parche cuadrado solo reordena sus píxeles.

Requiere una GPU con CUDA. Uso:
    python verificar_rotacion_cpu_gpu.py
"""

import torch
import torchvision.transforms.functional as TF
from PIL import Image
import numpy as np
import matplotlib.pyplot as plt

# 1. Parche RGB de 64x64 píxeles con ruido uniforme: cada píxel es
#    independiente de sus vecinos, así que no hay estructura que disimule
#    un error de interpolación.
ruido = np.random.randint(0, 256, (64, 64, 3), dtype=np.uint8)
img_pil = Image.fromarray(ruido)

# --- Ruta 1: rotación en CPU, sobre la imagen PIL ---
# TF.rotate recibe la imagen PIL y delega la rotación en Pillow; luego se
# convierte a tensor de punto flotante en [0, 1].
img_pil_rotada = TF.rotate(img_pil, 90)
tensor_desde_pil = TF.to_tensor(img_pil_rotada)

# --- Ruta 2: rotación en GPU, sobre un tensor CUDA ---
# El mismo parche se convierte primero a tensor, se envía a la GPU y se rota
# con la implementación de PyTorch; el resultado se devuelve a la CPU.
tensor_original = TF.to_tensor(img_pil).to('cuda')
tensor_gpu_rotado = TF.rotate(tensor_original, 90)
tensor_desde_gpu = tensor_gpu_rotado.cpu()

# --- Comparación numérica ---
# Diferencia absoluta píxel a píxel y canal a canal; basta con que un solo
# valor difiera para que el error máximo sea mayor que cero.
diferencia_absoluta = torch.abs(tensor_desde_pil - tensor_desde_gpu)
error_maximo = torch.max(diferencia_absoluta).item()

print(f"Error máximo absoluto entre PIL y GPU: {error_maximo}")
if error_maximo == 0.0:
    print("Veredicto: Transformaciones matemáticamente idénticas. Ninguna diferencia funcional.")
else:
    print("Veredicto: Existen divergencias por interpolación en el cálculo por GPU.")

# --- Comparación visual ---
# Original, las dos rotaciones y un mapa de calor de la diferencia. Los
# tensores se reordenan de (canal, alto, ancho) a (alto, ancho, canal) para
# que Matplotlib los muestre como imagen.
fig, axes = plt.subplots(1, 4, figsize=(16, 4))
axes[0].imshow(img_pil)
axes[0].set_title("Original (PIL)")

axes[1].imshow(tensor_desde_pil.permute(1, 2, 0))
axes[1].set_title("Rotado 90° (PIL)")

axes[2].imshow(tensor_desde_gpu.permute(1, 2, 0))
axes[2].set_title("Rotado 90° (GPU Tensor)")

# Diferencia sumada sobre los tres canales. La escala se fija entre 0 y 0,1
# para que cualquier discrepancia, aunque sea pequeña, resulte visible.
im = axes[3].imshow(diferencia_absoluta.sum(dim=0).numpy(), cmap='hot', vmin=0, vmax=0.1)
axes[3].set_title("Residuo (Diferencia)")
plt.colorbar(im, ax=axes[3])

for ax in axes: 
    ax.axis('off')

plt.tight_layout()
plt.show()
