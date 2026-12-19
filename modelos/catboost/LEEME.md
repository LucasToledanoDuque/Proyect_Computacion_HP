# Modelos: instrucciones de ejecución y uso

## Requisitos

- Python 3.13 (es la versión con la que se entrenaron los modelos).
- Las librerías de `requirements.txt`, con las versiones indicadas. Desde la raíz del repositorio:

```
pip install -r requirements.txt
```

Es importante usar las mismas versiones de `xgboost`, `catboost` y `scikit-learn`, porque los `.pkl` se guardan con ellas y con otras versiones pueden no cargar o dar avisos.

## Cómo reproducir el trabajo

1. Generar el dataset del modelo (si no está ya en el repositorio):
   `python ETL/TransformadasYCalculadas/calcular_target.py`
   Crea `ETL/TransformadasYCalculadas/dataset_modelo_5min.csv.gz`.
2. Abrir `modelos/catboost/modelos_xgboost_catboost.ipynb` y ejecutar todas las celdas ("Ejecutar todo"). Tarda unos 15 minutos, sobre todo por el ajuste de hiperparámetros, la validación cruzada temporal y el entrenamiento de los seis horizontes.
3. Las figuras, tablas y modelos se guardan en `modelos/catboost/resultados/`.

Los targets a 5, 10, 15 y 20 minutos no están en el dataset: se crean al principio del notebook moviendo la columna `P_renovable_MW` 1, 2, 3 y 4 filas (una fila son 5 minutos).

## Modelos exportados

En `modelos/catboost/resultados/modelos/`:

| Archivo | Modelo | Predice la generación renovable dentro de |
|---|---|---|
| `catboost_5min_final.pkl` | CatBoost ajustado | 5 minutos |
| `catboost_10min_final.pkl` | CatBoost ajustado | 10 minutos |
| `catboost_15min_final.pkl` | CatBoost ajustado | 15 minutos |
| `catboost_20min_final.pkl` | CatBoost ajustado | 20 minutos |
| `catboost_1h_final.pkl` | CatBoost ajustado (modelo final) | 1 hora |
| `xgboost_1h_final.pkl` | XGBoost ajustado | 1 hora |
| `catboost_24h_final.pkl` | CatBoost ajustado | 24 horas |

Cada `.pkl` es un diccionario con el modelo, la lista de variables en el orden en que hay que pasarlas, el nombre del target, el preprocesamiento necesario y las versiones de las librerías.

## Ejemplo de uso

```python
import joblib
import pandas as pd

paquete = joblib.load("modelos/catboost/resultados/modelos/catboost_1h_final.pkl")

datos = pd.read_csv("ETL/TransformadasYCalculadas/dataset_modelo_5min.csv.gz", index_col="timestamp")
datos = datos[datos["hay_lectura"] == 1]          # solo filas con lectura real

prediccion = paquete["modelo"].predict(datos[paquete["variables"]])
```

No hace falta escalar ni codificar las variables: los modelos de árboles las usan tal cual.
