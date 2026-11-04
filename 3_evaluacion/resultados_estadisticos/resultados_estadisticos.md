numpy 2.4.6 | scipy 1.17.1 | datos: CRUDOS

==============================================================================
  PSNR - ejecución v1 - 1c vs 4c - n = 3 escenas
==============================================================================
Escena                            1c          4c     Δ (4c-1c)
01 (Truck Town)                27.76       27.95        0.1873
02 (Material Testers)          36.93       37.38        0.4491
03 (Tonemapping)               35.00       35.63        0.6274

Media de Δ: 0.4213 | DE de Δ (ddof=1): 0.2214
t(2) = 3.296, p bilateral = 0.0810
Wilcoxon bilateral exacto: W = 0.0, p = 0.2500 (mínimo posible con n=3: 0,25)
d_z = 1.903
IC 95 % de Δ (t):            [-0.1287, 0.9712]
IC 95 % de d_z (t no central): [-0.172, 3.931]
IC 95 % de d_z (bootstrap, SOLO descriptivo; semilla 42): [1.31, 5.52] | válidos 8939/10000, descartados 1061, valores distintos 7
=> INCONCLUYENTE (no significativo, IC amplio; no es refutación)

==============================================================================
  SSIM - ejecución v1 - 1c vs 4c - n = 3 escenas
==============================================================================
Escena                            1c          4c     Δ (4c-1c)
01 (Truck Town)               0.8804      0.8875        0.0070
02 (Material Testers)         0.9569      0.9585        0.0016
03 (Tonemapping)              0.9384      0.9424        0.0039

Media de Δ: 0.0042 | DE de Δ (ddof=1): 0.0027
t(2) = 2.690, p bilateral = 0.1149
Wilcoxon bilateral exacto: W = 0.0, p = 0.2500 (mínimo posible con n=3: 0,25)
d_z = 1.553
IC 95 % de Δ (t):            [-0.0025, 0.0109]
IC 95 % de d_z (t no central): [-0.290, 3.314]
IC 95 % de d_z (bootstrap, SOLO descriptivo; semilla 42): [1.10, 3.37] | válidos 8939/10000, descartados 1061, valores distintos 7
=> INCONCLUYENTE (no significativo, IC amplio; no es refutación)

==============================================================================
  PSNR - ejecución v2 - 1c vs 4c - n = 3 escenas
==============================================================================
Escena                            1c          4c     Δ (4c-1c)
01 (Truck Town)                27.71       28.03        0.3179
02 (Material Testers)          36.98       37.72        0.7423
03 (Tonemapping)               35.12       35.93        0.8151

Media de Δ: 0.6251 | DE de Δ (ddof=1): 0.2685
t(2) = 4.032, p bilateral = 0.0564
Wilcoxon bilateral exacto: W = 0.0, p = 0.2500 (mínimo posible con n=3: 0,25)
d_z = 2.328
IC 95 % de Δ (t):            [-0.0420, 1.2922]
IC 95 % de d_z (t no central): [-0.044, 4.700]
IC 95 % de d_z (bootstrap, SOLO descriptivo; semilla 42): [1.68, 18.80] | válidos 8939/10000, descartados 1061, valores distintos 7
=> INCONCLUYENTE (no significativo, IC amplio; no es refutación)

==============================================================================
  SSIM - ejecución v2 - 1c vs 4c - n = 3 escenas
==============================================================================
Escena                            1c          4c     Δ (4c-1c)
01 (Truck Town)               0.8805      0.8913        0.0108
02 (Material Testers)         0.9570      0.9616        0.0046
03 (Tonemapping)              0.9388      0.9454        0.0066

Media de Δ: 0.0073 | DE de Δ (ddof=1): 0.0032
t(2) = 3.995, p bilateral = 0.0573
Wilcoxon bilateral exacto: W = 0.0, p = 0.2500 (mínimo posible con n=3: 0,25)
d_z = 2.307
IC 95 % de Δ (t):            [-0.0006, 0.0153]
IC 95 % de d_z (t no central): [-0.050, 4.662]
IC 95 % de d_z (bootstrap, SOLO descriptivo; semilla 42): [1.86, 5.19] | válidos 8939/10000, descartados 1061, valores distintos 7
=> INCONCLUYENTE (no significativo, IC amplio; no es refutación)

==============================================================================
  PSNR - ejecución v3 - 1c vs 4c - n = 3 escenas
==============================================================================
Escena                            1c          4c     Δ (4c-1c)
01 (Truck Town)                27.76       27.95        0.1858
02 (Material Testers)          36.97       37.69        0.7216
03 (Tonemapping)               35.07       35.81        0.7379

Media de Δ: 0.5484 | DE de Δ (ddof=1): 0.3142
t(2) = 3.023, p bilateral = 0.0942
Wilcoxon bilateral exacto: W = 0.0, p = 0.2500 (mínimo posible con n=3: 0,25)
d_z = 1.746
IC 95 % de Δ (t):            [-0.2320, 1.3289]
IC 95 % de d_z (t no central): [-0.223, 3.651]
IC 95 % de d_z (bootstrap, SOLO descriptivo; semilla 42): [1.16, 77.87] | válidos 8939/10000, descartados 1061, valores distintos 7
=> INCONCLUYENTE (no significativo, IC amplio; no es refutación)

==============================================================================
  SSIM - ejecución v3 - 1c vs 4c - n = 3 escenas
==============================================================================
Escena                            1c          4c     Δ (4c-1c)
01 (Truck Town)               0.8811      0.8894        0.0083
02 (Material Testers)         0.9569      0.9606        0.0037
03 (Tonemapping)              0.9389      0.9449        0.0060

Media de Δ: 0.0060 | DE de Δ (ddof=1): 0.0023
t(2) = 4.567, p bilateral = 0.0447
Wilcoxon bilateral exacto: W = 0.0, p = 0.2500 (mínimo posible con n=3: 0,25)
d_z = 2.637
IC 95 % de Δ (t):            [0.0003, 0.0116]
IC 95 % de d_z (t no central): [0.042, 5.269]
IC 95 % de d_z (bootstrap, SOLO descriptivo; semilla 42): [2.00, 5.60] | válidos 8939/10000, descartados 1061, valores distintos 7
=> A FAVOR de H1

==============================================================================
  PSNR - ejecución v4 - 1c vs 4c - n = 3 escenas
==============================================================================
Escena                            1c          4c     Δ (4c-1c)
01 (Truck Town)                27.63       28.04        0.4059
02 (Material Testers)          36.96       37.75        0.7934
03 (Tonemapping)               35.11       36.08        0.9758

Media de Δ: 0.7250 | DE de Δ (ddof=1): 0.2910
t(2) = 4.315, p bilateral = 0.0497
Wilcoxon bilateral exacto: W = 0.0, p = 0.2500 (mínimo posible con n=3: 0,25)
d_z = 2.491
IC 95 % de Δ (t):            [0.0021, 1.4479]
IC 95 % de d_z (t no central): [0.002, 5.001]
IC 95 % de d_z (bootstrap, SOLO descriptivo; semilla 42): [1.81, 8.69] | válidos 8939/10000, descartados 1061, valores distintos 7
=> A FAVOR de H1

==============================================================================
  SSIM - ejecución v4 - 1c vs 4c - n = 3 escenas
==============================================================================
Escena                            1c          4c     Δ (4c-1c)
01 (Truck Town)               0.8809      0.8909        0.0100
02 (Material Testers)         0.9574      0.9614        0.0040
03 (Tonemapping)              0.9400      0.9458        0.0058

Media de Δ: 0.0066 | DE de Δ (ddof=1): 0.0031
t(2) = 3.712, p bilateral = 0.0655
Wilcoxon bilateral exacto: W = 0.0, p = 0.2500 (mínimo posible con n=3: 0,25)
d_z = 2.143
IC 95 % de Δ (t):            [-0.0010, 0.0142]
IC 95 % de d_z (t no central): [-0.098, 4.365]
IC 95 % de d_z (bootstrap, SOLO descriptivo; semilla 42): [1.73, 4.98] | válidos 8939/10000, descartados 1061, valores distintos 7
=> INCONCLUYENTE (no significativo, IC amplio; no es refutación)


======================================================================================================================
  RESUMEN (n = 3 escenas; v1 principal, v2/v3/v4 sensibilidad)
======================================================================================================================
Métrica  Ejec.   Δ media       t    p (t)    d_z              IC Δ (t)   IC d_z (t no central)   Veredicto
PSNR     v1       0.4213   3.296   0.0810   1.90     [-0.1287, 0.9712]         [-0.172, 3.931]   INCONCLUYENTE (no significativo, IC amplio; no es refutación)
SSIM     v1       0.0042   2.690   0.1149   1.55     [-0.0025, 0.0109]         [-0.290, 3.314]   INCONCLUYENTE (no significativo, IC amplio; no es refutación)
PSNR     v2       0.6251   4.032   0.0564   2.33     [-0.0420, 1.2922]         [-0.044, 4.700]   INCONCLUYENTE (no significativo, IC amplio; no es refutación)
SSIM     v2       0.0073   3.995   0.0573   2.31     [-0.0006, 0.0153]         [-0.050, 4.662]   INCONCLUYENTE (no significativo, IC amplio; no es refutación)
PSNR     v3       0.5484   3.023   0.0942   1.75     [-0.2320, 1.3289]         [-0.223, 3.651]   INCONCLUYENTE (no significativo, IC amplio; no es refutación)
SSIM     v3       0.0060   4.567   0.0447   2.64      [0.0003, 0.0116]          [0.042, 5.269]   A FAVOR de H1
PSNR     v4       0.7250   4.315   0.0497   2.49      [0.0021, 1.4479]          [0.002, 5.001]   A FAVOR de H1
SSIM     v4       0.0066   3.712   0.0655   2.14     [-0.0010, 0.0142]         [-0.098, 4.365]   INCONCLUYENTE (no significativo, IC amplio; no es refutación)


==============================================================================
  POTENCIA de la prueba t pareada bilateral (alfa = 0.05)
==============================================================================
d_z mínimo detectable con una potencia del 80%:
  n = 3: d_z = 3.264
  n = 4: d_z = 2.128
  n = 5: d_z = 1.682
Potencia con n = 3 para los tamaños de efecto convencionales:
  d_z = 0.2: potencia = 5.6%
  d_z = 0.5: potencia = 8.4%
  d_z = 0.8: potencia = 13.5%

