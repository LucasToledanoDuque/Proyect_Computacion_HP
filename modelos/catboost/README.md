# CatBoost (modelo final) y XGBoost

## Contenido de la carpeta

| Archivo o carpeta | Qué es |
|---|---|
| `modelos_xgboost_catboost.ipynb` | Notebook con el entrenamiento, el ajuste, la comparación y la exportación |
| `division_datos.py` | División común de los datos (la usan todos los modelos del grupo) |
| `modelo_final.py` | Crea el archivo del modelo final y permite cargarlo y predecir con él |
| `resultados/figuras` | Gráficos del notebook |
| `resultados/tablas` | Tablas de métricas y comparaciones |
| `resultados/modelos` | Modelos exportados (`.pkl`) |
| `catboost_info/` | Carpeta temporal que crea CatBoost al entrenar (no se sube a Git) |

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
2. Abrir `modelos/catboost/modelos_xgboost_catboost.ipynb` y ejecutar todas las celdas ("Ejecutar todo"). Tarda unos 15 minutos, sobre todo por el ajuste de hiperparámetros, la validación cruzada y el entrenamiento de los seis horizontes.
3. Las figuras, tablas y modelos se guardan en `modelos/catboost/resultados/`.

## Modelos exportados

En `modelos/catboost/resultados/modelos/`:

| Archivo | Qué contiene |
|---|---|
| **`catboost_modelo_final.pkl`** | **Modelo final para la aplicación:** los seis CatBoost juntos (5, 10, 15 y 20 minutos, 1 hora y 24 horas), con las variables, el preprocesamiento y las versiones |
| `xgboost_1h_final.pkl` | XGBoost ajustado a 1 hora, el modelo con el que comparamos |

## Uso del modelo final en la aplicación

```python
import sys
sys.path.append("modelos/catboost")
from modelo_final import cargar_modelo_final, predecir, horizontes_disponibles

paquete = cargar_modelo_final()
horizontes_disponibles(paquete)          # ['5 min', '10 min', '15 min', '20 min', '1 hora', '24 horas']

predecir(paquete, datos, "1 hora")       # predicción de un horizonte (MW)
predecir(paquete, datos)                 # tabla con todos los horizontes
```

`datos` tiene que tener las columnas del dataset del modelo (las que genera `calcular_target.py`), solo con filas con `hay_lectura == 1`. No hace falta escalar ni codificar nada.

El archivo también se puede cargar sin `modelo_final.py`, porque es un diccionario:

```python
import joblib
paquete = joblib.load("modelos/catboost/resultados/modelos/catboost_modelo_final.pkl")
modelo = paquete["horizontes"]["1 hora"]["modelo"]
prediccion = modelo.predict(datos[paquete["variables"]])
```
