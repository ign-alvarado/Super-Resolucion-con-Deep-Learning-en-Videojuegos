# Verificación del sentido de los desplazamientos del jitter

Notebook: `TT2_EJE_Y.ipynb` (Google Colab). Análisis a posteriori, descriptivo y sin entrenamiento. No interviene en el contraste de H1.

**Qué hace.** Reduce el ground truth a 540p promediando bloques de 2x2 y registra cada cuadro de la ráfaga contra esa referencia con `phase_cross_correlation` de scikit-image (ventana de Hann, sin normalización por fase, sobremuestreo 100), en escala de grises, en las 500 posiciones de entrenamiento y las 3 de evaluación.

**Salidas.**
- `eje_y_registros.csv`: desplazamiento medido por posición y cuadro.
- `eje_y_resumen.csv`: medianas por cuadro, valores de la Tabla 5 y porcentaje de posiciones con el mismo signo.

**Resultado (Sección 5.3.3 del informe).** Los valores de la Tabla 5 coinciden en signo con el desplazamiento del contenido en coordenadas de imagen (X hacia la derecha, Y hacia abajo); la posición de muestreo es la opuesta. La magnitud medida es de 0,72 a 0,90 veces la nominal. El patrón se recupera con claridad en 7 de las 10 escenas de entrenamiento.

**Limitaciones.** El análisis se apoya en el signo, no en la magnitud. No verifica el signo con que el TAA de Godot aplica sus fases.
