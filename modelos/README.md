# Modelos del Gemelo Digital de Aruba

Cada modelo tiene su propia carpeta. Dentro de cada una va su notebook, su `LEEME.md` y una carpeta `resultados/` con sus figuras, tablas y modelos exportados en `.pkl`.

```
modelos/
├── catboost/              # XGBoost y CatBoost (modelo final: CatBoost) + division_datos.py
├── sarimax/               # SARIMAX
├── holt_winters/          # Holt-Winters
└── lstm/                  # LSTM
```

## Reglas comunes para que los modelos se puedan comparar

Todos los modelos usan `catboost/division_datos.py`, así entrenan y se evalúan con los mismos datos, fechas y métricas.

| Parte | Fechas | Para qué |
|---|---|---|
| Train | 01/09/2025 – 30/04/2026 | Entrenar |
| Validación | 01/05/2026 – 30/06/2026 | Ajustar hiperparámetros (o `TimeSeriesSplit` sobre train + validación) |
| Test | 01/07/2026 – 17/09/2026 | Solo la evaluación final |

- Horizontes: 5, 10, 15 y 20 minutos, 1 hora y 24 horas.
- Métricas: MAE, RMSE y R², en train y en test, comparadas con la persistencia.
- Nunca se entrena ni se eligen hiperparámetros con el test. Nunca se baraja al azar (es una serie temporal).

## Cómo usar la división desde un notebook de una subcarpeta

```python
import sys
sys.path.append("../catboost")   # division_datos.py está en modelos/catboost/

from division_datos import cargar_datos, dividir, variables_modelo, evaluar, persistencia, TARGETS

datos = cargar_datos()
train, val, test = dividir(datos, TARGETS["1 hora"])
variables = variables_modelo(datos)
```

## Qué tiene que dejar cada modelo en su carpeta

1. El notebook ejecutado y comentado.
2. `resultados/figuras`, `resultados/tablas` y `resultados/modelos` (los `.pkl`).
3. Un `LEEME.md` con las dependencias y cómo cargar el modelo y predecir.
