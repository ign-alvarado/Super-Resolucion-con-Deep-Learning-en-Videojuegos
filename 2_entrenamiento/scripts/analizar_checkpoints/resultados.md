Archivos encontrados: 8

========================================================================================
ARCHIVO: checkpoint_espcn_1frame_v1.pt  (330,619 bytes)
========================================================================================
Formato zip v3 | byteorder: little | serialization_id: 1264777550760011175301034002709064120251
Claves de primer nivel: ['epoch', 'model_state', 'optimizer_state', 'scheduler_state', 'best_psnr', 'epochs_sin_mejora']

[Valores escalares]
  epoch: 14
  best_psnr: 36.08767839462038   (exacto: 36.087678394620382960056304000318050384521484375)
  epochs_sin_mejora: 0

[Modelo]  (clave: 'model_state')
  Tensores: 6 | Parámetros totales: 26,796 | Device original: cuda:0
  - layer1: Conv2d(3 -> 64, kernel 5x5)
  - layer2: Conv2d(64 -> 32, kernel 3x3)
  - layer3: Conv2d(32 -> 12, kernel 3x3)
  * Última capa con 12 canales = 3·2² -> posible PixelShuffle x2 (super-resolución, 3 canal(es) de color). Entrada de 3 canales (1 frame RGB).
  sha256 de pesos: 3388a6ee8031c42e…
  NaN/Inf en pesos: no

[Optimizador]
  grupo 0: lr=1e-05, betas=(0.9, 0.999), eps=1e-08, weight_decay=0
  Pasos de optimización (step): [8445]
  -> 563 pasos/época (suponiendo 'epoch' con base 0 y 15 épocas completadas)

[Scheduler]
  factor: 0.1
  default_min_lr: 0
  min_lrs: [0]
  patience: 5
  cooldown: 0
  eps: 1e-08
  last_epoch: 15
  _last_lr: [1e-05]
  mode_worse: inf
  mode: 'min'
  threshold: 0.0001
  threshold_mode: 'rel'
  best: 28.897356638832697
  cooldown_counter: 0
  num_bad_epochs: 0

[PSNR]  best_psnr = 36.08767839462038 dB
  Valor exacto (todas las cifras): 36.087678394620382960056304000318050384521484375

[Avisos]
  ⚠ El scheduler usa mode='min' pero hay un PSNR (más alto = mejor). Si se le pasó el PSNR, el LR pudo decaer sin motivo; revisa mode='max'.

========================================================================================
ARCHIVO: checkpoint_espcn_1frame_v2.pt  (330,773 bytes)
========================================================================================
Formato zip v3 | byteorder: little | serialization_id: 1264777550760011175303998045140443299286
Claves de primer nivel: ['epoch', 'model_state', 'optimizer_state', 'scheduler_state', 'best_psnr']

[Valores escalares]
  epoch: 30
  best_psnr: 35.90196183776855   (exacto: 35.9019618377685532095711096189916133880615234375)

[Modelo]  (clave: 'model_state')
  Tensores: 6 | Parámetros totales: 26,796 | Device original: cuda:0
  - layer1: Conv2d(3 -> 64, kernel 5x5)
  - layer2: Conv2d(64 -> 32, kernel 3x3)
  - layer3: Conv2d(32 -> 12, kernel 3x3)
  * Última capa con 12 canales = 3·2² -> posible PixelShuffle x2 (super-resolución, 3 canal(es) de color). Entrada de 3 canales (1 frame RGB).
  sha256 de pesos: f203444cd6c3006f…
  NaN/Inf en pesos: no

[Optimizador]
  grupo 0: lr=1.0000000000000004e-08, betas=(0.9, 0.999), eps=1e-08, weight_decay=0
  Pasos de optimización (step): [34875]
  -> 1125 pasos/época (suponiendo 'epoch' con base 0 y 31 épocas completadas)

[Scheduler]
  factor: 0.1
  default_min_lr: 0
  min_lrs: [0]
  patience: 5
  cooldown: 0
  eps: 1e-08
  last_epoch: 31
  _last_lr: [1.0000000000000004e-08]
  mode_worse: inf
  mode: 'min'
  threshold: 0.0001
  threshold_mode: 'rel'
  best: 32.569108016967775
  cooldown_counter: 0
  num_bad_epochs: 0

[PSNR]  best_psnr = 35.90196183776855 dB
  Valor exacto (todas las cifras): 35.9019618377685532095711096189916133880615234375

[Avisos]
  ⚠ El scheduler usa mode='min' pero hay un PSNR (más alto = mejor). Si se le pasó el PSNR, el LR pudo decaer sin motivo; revisa mode='max'.
  ⚠ No hay contador 'epochs_sin_mejora': no se puede confirmar que los pesos guardados correspondan a la época del best_psnr.

========================================================================================
ARCHIVO: checkpoint_espcn_1frame_v3.pt  (330,773 bytes)
========================================================================================
Formato zip v3 | byteorder: little | serialization_id: 1264777550760011175312687951165201755194
Claves de primer nivel: ['epoch', 'model_state', 'optimizer_state', 'scheduler_state', 'best_psnr', 'epochs_sin_mejora']

[Valores escalares]
  epoch: 22
  best_psnr: 35.701805235847594   (exacto: 35.70180523584759413324718479998409748077392578125)
  epochs_sin_mejora: 0

[Modelo]  (clave: 'model_state')
  Tensores: 6 | Parámetros totales: 26,796 | Device original: cuda:0
  - layer1: Conv2d(3 -> 64, kernel 5x5)
  - layer2: Conv2d(64 -> 32, kernel 3x3)
  - layer3: Conv2d(32 -> 12, kernel 3x3)
  * Última capa con 12 canales = 3·2² -> posible PixelShuffle x2 (super-resolución, 3 canal(es) de color). Entrada de 3 canales (1 frame RGB).
  sha256 de pesos: bdf4e573b0548f2b…
  NaN/Inf en pesos: no

[Optimizador]
  grupo 0: lr=1e-05, betas=(0.9, 0.999), eps=1e-08, weight_decay=0
  Pasos de optimización (step): [12949]
  -> 563 pasos/época (suponiendo 'epoch' con base 0 y 23 épocas completadas)

[Scheduler]
  factor: 0.1
  default_min_lr: 0
  min_lrs: [0]
  patience: 5
  cooldown: 0
  eps: 1e-08
  last_epoch: 23
  _last_lr: [1e-05]
  mode_worse: -inf
  mode: 'max'
  threshold: 0.0001
  threshold_mode: 'rel'
  best: 35.701805235847594
  cooldown_counter: 0
  num_bad_epochs: 0

[PSNR]  best_psnr = 35.701805235847594 dB
  Valor exacto (todas las cifras): 35.70180523584759413324718479998409748077392578125

========================================================================================
ARCHIVO: checkpoint_espcn_1frame_v4.pt  (330,773 bytes)
========================================================================================
Formato zip v3 | byteorder: little | serialization_id: 1264777550760011175301813910849042112460
Claves de primer nivel: ['epoch', 'model_state', 'optimizer_state', 'scheduler_state', 'best_psnr', 'epochs_sin_mejora']

[Valores escalares]
  epoch: 44
  best_psnr: 36.13847807312012   (exacto: 36.13847807312011894964598468504846096038818359375)
  epochs_sin_mejora: 0

[Modelo]  (clave: 'model_state')
  Tensores: 6 | Parámetros totales: 26,796 | Device original: cuda:0
  - layer1: Conv2d(3 -> 64, kernel 5x5)
  - layer2: Conv2d(64 -> 32, kernel 3x3)
  - layer3: Conv2d(32 -> 12, kernel 3x3)
  * Última capa con 12 canales = 3·2² -> posible PixelShuffle x2 (super-resolución, 3 canal(es) de color). Entrada de 3 canales (1 frame RGB).
  sha256 de pesos: 1b0662455c141a71…
  NaN/Inf en pesos: no

[Optimizador]
  grupo 0: lr=1.0000000000000002e-06, betas=(0.9, 0.999), eps=1e-08, weight_decay=0
  Pasos de optimización (step): [50625]
  -> 1125 pasos/época (suponiendo 'epoch' con base 0 y 45 épocas completadas)

[Scheduler]
  factor: 0.1
  default_min_lr: 0
  min_lrs: [0]
  patience: 5
  cooldown: 0
  eps: 1e-08
  last_epoch: 45
  _last_lr: [1.0000000000000002e-06]
  mode_worse: -inf
  mode: 'max'
  threshold: 0.0001
  threshold_mode: 'rel'
  best: 36.13847807312012
  cooldown_counter: 0
  num_bad_epochs: 0

[PSNR]  best_psnr = 36.13847807312012 dB
  Valor exacto (todas las cifras): 36.13847807312011894964598468504846096038818359375

========================================================================================
ARCHIVO: checkpoint_espcn_4frame_v1.pt  (503,419 bytes)
========================================================================================
Formato zip v3 | byteorder: little | serialization_id: 1264777550760011175309075028650099139027
Claves de primer nivel: ['epoch', 'model_state', 'optimizer_state', 'scheduler_state', 'best_psnr', 'epochs_sin_mejora']

[Valores escalares]
  epoch: 28
  best_psnr: 36.4144162980337   (exacto: 36.41441629803370005902252160012722015380859375)
  epochs_sin_mejora: 0

[Modelo]  (clave: 'model_state')
  Tensores: 6 | Parámetros totales: 41,196 | Device original: cuda:0
  - layer1: Conv2d(12 -> 64, kernel 5x5)
  - layer2: Conv2d(64 -> 32, kernel 3x3)
  - layer3: Conv2d(32 -> 12, kernel 3x3)
  * Última capa con 12 canales = 3·2² -> posible PixelShuffle x2 (super-resolución, 3 canal(es) de color). Entrada de 12 canales = 4 frames RGB apilados.
  sha256 de pesos: a359054c749ab5a9…
  NaN/Inf en pesos: no

[Optimizador]
  grupo 0: lr=1.0000000000000002e-07, betas=(0.9, 0.999), eps=1e-08, weight_decay=0
  Pasos de optimización (step): [16327]
  -> 563 pasos/época (suponiendo 'epoch' con base 0 y 29 épocas completadas)

[Scheduler]
  factor: 0.1
  default_min_lr: 0
  min_lrs: [0]
  patience: 5
  cooldown: 0
  eps: 1e-08
  last_epoch: 29
  _last_lr: [1.0000000000000002e-07]
  mode_worse: inf
  mode: 'min'
  threshold: 0.0001
  threshold_mode: 'rel'
  best: 30.612856849791513
  cooldown_counter: 0
  num_bad_epochs: 4

[PSNR]  best_psnr = 36.4144162980337 dB
  Valor exacto (todas las cifras): 36.41441629803370005902252160012722015380859375

[Avisos]
  ⚠ El scheduler usa mode='min' pero hay un PSNR (más alto = mejor). Si se le pasó el PSNR, el LR pudo decaer sin motivo; revisa mode='max'.

========================================================================================
ARCHIVO: checkpoint_espcn_4frame_v2.pt  (503,573 bytes)
========================================================================================
Formato zip v3 | byteorder: little | serialization_id: 1264777550760011175315395411742959804979
Claves de primer nivel: ['epoch', 'model_state', 'optimizer_state', 'scheduler_state', 'best_psnr']

[Valores escalares]
  epoch: 17
  best_psnr: 36.6275477142334   (exacto: 36.6275477142334011659841053187847137451171875)

[Modelo]  (clave: 'model_state')
  Tensores: 6 | Parámetros totales: 41,196 | Device original: cuda:0
  - layer1: Conv2d(12 -> 64, kernel 5x5)
  - layer2: Conv2d(64 -> 32, kernel 3x3)
  - layer3: Conv2d(32 -> 12, kernel 3x3)
  * Última capa con 12 canales = 3·2² -> posible PixelShuffle x2 (super-resolución, 3 canal(es) de color). Entrada de 12 canales = 4 frames RGB apilados.
  sha256 de pesos: 8fbc494c58faf6d4…
  NaN/Inf en pesos: no

[Optimizador]
  grupo 0: lr=1e-05, betas=(0.9, 0.999), eps=1e-08, weight_decay=0
  Pasos de optimización (step): [20250]
  -> 1125 pasos/época (suponiendo 'epoch' con base 0 y 18 épocas completadas)

[Scheduler]
  factor: 0.1
  default_min_lr: 0
  min_lrs: [0]
  patience: 5
  cooldown: 0
  eps: 1e-08
  last_epoch: 18
  _last_lr: [1e-05]
  mode_worse: inf
  mode: 'min'
  threshold: 0.0001
  threshold_mode: 'rel'
  best: 31.542940353393554
  cooldown_counter: 0
  num_bad_epochs: 2

[PSNR]  best_psnr = 36.6275477142334 dB
  Valor exacto (todas las cifras): 36.6275477142334011659841053187847137451171875

[Avisos]
  ⚠ El scheduler usa mode='min' pero hay un PSNR (más alto = mejor). Si se le pasó el PSNR, el LR pudo decaer sin motivo; revisa mode='max'.
  ⚠ No hay contador 'epochs_sin_mejora': no se puede confirmar que los pesos guardados correspondan a la época del best_psnr.

========================================================================================
ARCHIVO: checkpoint_espcn_4frame_v3.pt  (503,573 bytes)
========================================================================================
Formato zip v3 | byteorder: little | serialization_id: 1264777550760011175310657375851235568338
Claves de primer nivel: ['epoch', 'model_state', 'optimizer_state', 'scheduler_state', 'best_psnr', 'epochs_sin_mejora']

[Valores escalares]
  epoch: 46
  best_psnr: 36.7557568928552   (exacto: 36.755756892855202977443695999681949615478515625)
  epochs_sin_mejora: 0

[Modelo]  (clave: 'model_state')
  Tensores: 6 | Parámetros totales: 41,196 | Device original: cuda:0
  - layer1: Conv2d(12 -> 64, kernel 5x5)
  - layer2: Conv2d(64 -> 32, kernel 3x3)
  - layer3: Conv2d(32 -> 12, kernel 3x3)
  * Última capa con 12 canales = 3·2² -> posible PixelShuffle x2 (super-resolución, 3 canal(es) de color). Entrada de 12 canales = 4 frames RGB apilados.
  sha256 de pesos: 2c9f9b6c7b449ebb…
  NaN/Inf en pesos: no

[Optimizador]
  grupo 0: lr=1e-05, betas=(0.9, 0.999), eps=1e-08, weight_decay=0
  Pasos de optimización (step): [26461]
  -> 563 pasos/época (suponiendo 'epoch' con base 0 y 47 épocas completadas)

[Scheduler]
  factor: 0.1
  default_min_lr: 0
  min_lrs: [0]
  patience: 5
  cooldown: 0
  eps: 1e-08
  last_epoch: 47
  _last_lr: [1e-05]
  mode_worse: -inf
  mode: 'max'
  threshold: 0.0001
  threshold_mode: 'rel'
  best: 36.7557568928552
  cooldown_counter: 0
  num_bad_epochs: 0

[PSNR]  best_psnr = 36.7557568928552 dB
  Valor exacto (todas las cifras): 36.755756892855202977443695999681949615478515625

========================================================================================
ARCHIVO: checkpoint_espcn_4frame_v4.pt  (503,573 bytes)
========================================================================================
Formato zip v3 | byteorder: little | serialization_id: 1264777550760011175305671818796710263629
Claves de primer nivel: ['epoch', 'model_state', 'optimizer_state', 'scheduler_state', 'best_psnr', 'epochs_sin_mejora']

[Valores escalares]
  epoch: 31
  best_psnr: 36.790871551513675   (exacto: 36.790871551513674830857780762016773223876953125)
  epochs_sin_mejora: 0

[Modelo]  (clave: 'model_state')
  Tensores: 6 | Parámetros totales: 41,196 | Device original: cuda:0
  - layer1: Conv2d(12 -> 64, kernel 5x5)
  - layer2: Conv2d(64 -> 32, kernel 3x3)
  - layer3: Conv2d(32 -> 12, kernel 3x3)
  * Última capa con 12 canales = 3·2² -> posible PixelShuffle x2 (super-resolución, 3 canal(es) de color). Entrada de 12 canales = 4 frames RGB apilados.
  sha256 de pesos: 0d809823c7897788…
  NaN/Inf en pesos: no

[Optimizador]
  grupo 0: lr=1e-05, betas=(0.9, 0.999), eps=1e-08, weight_decay=0
  Pasos de optimización (step): [36000]
  -> 1125 pasos/época (suponiendo 'epoch' con base 0 y 32 épocas completadas)

[Scheduler]
  factor: 0.1
  default_min_lr: 0
  min_lrs: [0]
  patience: 5
  cooldown: 0
  eps: 1e-08
  last_epoch: 32
  _last_lr: [1e-05]
  mode_worse: -inf
  mode: 'max'
  threshold: 0.0001
  threshold_mode: 'rel'
  best: 36.790871551513675
  cooldown_counter: 0
  num_bad_epochs: 0

[PSNR]  best_psnr = 36.790871551513675 dB
  Valor exacto (todas las cifras): 36.790871551513674830857780762016773223876953125

========================================================================================
RESUMEN COMPARATIVO (ordenado por mejor PSNR)
========================================================================================
 #  archivo                                best_psnr (dB)  época   LR final    params
 1  checkpoint_espcn_4frame_v4.pt      36.790871551513675     31      1e-05     41196
 2  checkpoint_espcn_4frame_v3.pt        36.7557568928552     46      1e-05     41196
 3  checkpoint_espcn_4frame_v2.pt        36.6275477142334     17      1e-05     41196
 4  checkpoint_espcn_4frame_v1.pt        36.4144162980337     28      1e-07     41196
 5  checkpoint_espcn_1frame_v4.pt       36.13847807312012     44      1e-06     26796
 6  checkpoint_espcn_1frame_v1.pt       36.08767839462038     14      1e-05     26796
 7  checkpoint_espcn_1frame_v2.pt       35.90196183776855     30      1e-08     26796
 8  checkpoint_espcn_1frame_v3.pt      35.701805235847594     22      1e-05     26796

>>> MEJOR PSNR: checkpoint_espcn_4frame_v4.pt
    36.790871551513675 dB
    valor exacto: 36.790871551513674830857780762016773223876953125
    ventaja sobre el peor (checkpoint_espcn_1frame_v3.pt): 1.0890663156660807 dB