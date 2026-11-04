# Verificación del sentido de los desplazamientos del jitter

Notebook: `TT2_EJE_Y.ipynb` (Google Colab). Análisis a posteriori, descriptivo y sin entrenamiento. No interviene en el contraste de H1.

**Qué hace.** Reduce el ground truth a 540p promediando bloques de 2x2 y registra cada cuadro de la ráfaga contra esa referencia con `phase_cross_correlation` de scikit-image (ventana de Hann, sin normalización por fase, sobremuestreo 100), en escala de grises, en las 500 posiciones de entrenamiento y las 3 de evaluación.

**Salidas.**
- `eje_y_registros.csv`: desplazamiento medido por posición y cuadro.
- `eje_y_resumen.csv`: medianas por cuadro, valores de la Tabla 5 y porcentaje de posiciones con el mismo signo.

**Resultado (Sección 5.3.3 y Tabla 11 del informe).** Los valores de la Tabla 5 coinciden en signo con el desplazamiento del contenido en coordenadas de imagen (X hacia la derecha, Y hacia abajo); la posición de muestreo es la opuesta (-oₙ). El patrón se recupera con claridad en 7 de las 10 escenas de entrenamiento, pero no en las 02, 03 y 06. En evaluación se recupera en los cuatro cuadros de las escenas 02 y 03 y en los cuadros 1 y 4 de la escena 01. En las 350 posiciones de las siete escenas de entrenamiento con el patrón recuperado, la mediana de la razón entre el desplazamiento medido y el nominal es 0,78, 0,84, 0,89 y 0,90 para los cuadros 1 a 4.

**Limitaciones.** El análisis se apoya en el signo, no en la magnitud: la atenuación medida no se analizó y podría deberse al método de registro, porque la referencia promediada en bloques de 2x2 no equivale a un muestreo puntual. Las fallas de registro en algunas escenas se atribuyen con más probabilidad al método, porque el desplazamiento se aplicó con el mismo código en todas, aunque su contenido no se analizó. Las coordenadas de `eje_y_registros.csv` están redondeadas a 0,01 px. No verifica el signo con que el TAA de Godot aplica sus fases.
