# LSTM

Modelo LSTM (red neuronal recurrente, PyTorch) que predice la generación renovable de Aruba (eólica de Vader Piet + solar de Sunrise, en MW) a seis horizontes: 5, 10, 15 y 20 minutos, 1 hora y 24 horas. Se entrena un modelo por horizonte.

## Resultados en test

Mismo test que el resto de modelos (01/07/2026 - 17/09/2026) y misma persistencia de referencia.

| Horizonte | MAE persistencia (MW) | MAE LSTM (MW) | RMSE LSTM (MW) | R² LSTM | Mejora sobre la persistencia |
|---|---|---|---|---|---|
| 5 min | 0,176 | 0,169 | 0,260 | 0,995 | 4 % |
| 10 min | 0,246 | 0,218 | 0,346 | 0,992 | 11 % |
| 15 min | 0,314 | 0,264 | 0,418 | 0,988 | 16 % |
| 20 min | 0,383 | 0,302 | 0,484 | 0,984 | 21 % |
| 1 hora | 0,919 | 0,519 | 0,861 | 0,949 | 44 % |
| 24 horas | 1,961 | 1,802 | 2,491 | 0,569 | 8 % |

Las métricas completas (train, validación y test) están en `resultados/tablas/metricas_horizontes.csv`.

## Contenido de la carpeta

- `modelo_lstm.ipynb`: notebook ejecutado y comentado (datos, ventanas, ajuste de hiperparámetros, entrenamiento y evaluación).
- `predecir_lstm.py`: clase del modelo y funciones para cargar el `.pkl` y predecir.
- `resultados/figuras/`: curva de aprendizaje, predicción frente a real, residuos (a 1 hora) y MAE por horizonte.
- `resultados/tablas/`: métricas en train, validación y test.
- `resultados/modelos/lstm_horizontes.pkl`: pesos de los seis modelos, escaladores, lista de variables y configuración.

## Cómo está hecho

- **Datos**: `../catboost/division_datos.py` (mismas fechas y variables que el resto de modelos; 50 variables, conjunto B).
- **Limpieza**: la variable `turistas_stopover_dia_medio` no tiene dato en septiembre de 2026 y se rellena con el último valor conocido (agosto). En train se descartan las primeras 24 h de cada tramo continuo, donde faltan los retardos.
- **Ventanas**: cada muestra son las últimas 12 filas consecutivas (1 hora de historia). Ninguna ventana cruza un hueco en el tiempo ni contiene nulos. Cada ventana va a train, validación o test según la fecha de su última fila, de modo que el test conserva las mismas filas que el resto de modelos.
- **Escalado**: `StandardScaler` ajustado solo con train; el objetivo también se escala con la media y desviación de train.
- **Arquitectura**: LSTM de 2 capas y 128 neuronas, con dropout 0,3 entre capas y una capa lineal final sobre el último paso de la ventana.
- **Entrenamiento**: Adam (lr 1e-3, weight decay 1e-4), pérdida MAE (L1), lotes de 256, parada temprana con paciencia 5 sobre el MAE de validación y semilla 42.
- **Hiperparámetros**: ajustados solo con la validación y solo a 1 hora (tamaño, capas, dropout, weight decay y longitud de ventana); la misma configuración se aplica al resto de horizontes. El test no se ha usado para decidir nada.

## Dependencias

Python 3.13. Librerías del `requirements.txt` del proyecto (pandas, numpy, scikit-learn, joblib, matplotlib) más PyTorch, que no está en ese archivo:

```
pip install torch
```

Versión usada: torch 2.16.0 (CPU).

## Cargar el modelo y predecir

Desde la raíz del proyecto:

```python
import sys
sys.path.append("modelos/catboost")
sys.path.append("modelos/lstm")

from division_datos import cargar_datos
from predecir_lstm import cargar, predecir

datos = cargar_datos()
# Septiembre de 2026 no tiene dato de turistas: se rellena con el último valor conocido
datos["turistas_stopover_dia_medio"] = datos["turistas_stopover_dia_medio"].ffill()

paquete, modelos = cargar()
historial = datos.tail(12)           # últimas 12 filas, una cada 5 minutos
print(predecir(paquete, modelos, historial, "1 hora"))   # MW dentro de una hora
```

Los horizontes disponibles son `"5 min"`, `"10 min"`, `"15 min"`, `"20 min"`, `"1 hora"` y `"24 horas"`. El historial debe tener al menos 12 filas consecutivas (sin huecos) y todas las variables de entrada.

## Limitaciones

- A 24 horas la mejora sobre la persistencia es pequeña (8 %) y el modelo queda por detrás de CatBoost y SARIMAX. La configuración se ajustó a 1 hora con una ventana de solo 1 hora de historia; no se ha probado una ventana más larga para este horizonte.
- Hay variabilidad entre ejecuciones: con la misma configuración, el MAE de validación a 1 hora varió entre 0,484 y 0,502 según la semilla. Diferencias de 0,01 o 0,02 MW entre configuraciones no son significativas.
- A 5 minutos la persistencia ya es muy buena y el LSTM apenas la mejora.
- La red necesita 12 filas consecutivas sin huecos ni nulos para predecir.