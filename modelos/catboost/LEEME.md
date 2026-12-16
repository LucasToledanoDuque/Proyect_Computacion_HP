# CatBoost (modelo final) y XGBoost

## Contenido de la carpeta

| Archivo | Qué es |
|---|---|
| `modelos_xgboost_catboost.ipynb` | Notebook con el entrenamiento, el ajuste, la comparación y la exportación |
| `division_datos.py` | División común de los datos (la usan todos los modelos del grupo) |
| `modelo_final.py` | Junta los CatBoost de todos los horizontes en un solo archivo y permite predecir con él |
| `resultados/` | Figuras, tablas y modelos exportados |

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
2. Abrir `modelos/catboost/modelos_xgboost_catboost.ipynb` y ejecutar todas las celdas ("Ejecutar todo"). Tarda unos 15 minutos.
3. Las figuras, tablas y modelos se guardan en `modelos/catboost/resultados/`.
4. El notebook crea al final `catboost_modelo_final.pkl`. Si solo se quiere rehacer ese archivo a partir de los individuales: `python modelos/catboost/modelo_final.py`.

## Modelos exportados

En `modelos/catboost/resultados/modelos/`:

| Archivo | Qué contiene |
|---|---|
| **`catboost_modelo_final.pkl`** | **Modelo final para la aplicación: los seis CatBoost juntos (5, 10, 15 y 20 min, 1 h y 24 h)** |
| `catboost_5min_final.pkl` … `catboost_24h_final.pkl` | El CatBoost de cada horizonte por separado |
| `xgboost_1h_final.pkl` | XGBoost ajustado a 1 hora (segundo modelo de la comparación) |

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

Sin usar `modelo_final.py`, el archivo también se puede cargar directamente, porque es un diccionario:

```python
import joblib
paquete = joblib.load("modelos/catboost/resultados/modelos/catboost_modelo_final.pkl")
modelo = paquete["horizontes"]["1 hora"]["modelo"]
prediccion = modelo.predict(datos[paquete["variables"]])
```
