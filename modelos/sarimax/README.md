# SARIMAX

Modelo SARIMAX con variables externas (meteorología y calendario) para predecir `P_renovable_MW` a **1 hora** y a **24 horas**.

## Contenido de la carpeta

| Archivo | Qué es |
|---|---|
| `modeladoSariMax.ipynb` | Notebook ejecutado y comentado: datos, análisis (ACF/PACF), ajuste, residuos y test |
| `predecir_sarimax.py` | Funciones para cargar los modelos exportados y predecir |
| `resultados/figuras/` | Gráficos del notebook (numerados en el orden en que aparecen) |
| `resultados/tablas/` | Métricas en `.csv` |
| `resultados/modelos/sarimax_1h.pkl`, `sarimax_24h.pkl` | Modelos exportados (ver más abajo) |

## Qué hace el modelo

1. **Agregación horaria.** Los datos de 5 minutos se pasan a media horaria. Con datos de 5 minutos la estacionalidad diaria sería `s = 288`, inviable para un SARIMAX; con horas es `s = 24`.
2. **Huecos.** Los dos periodos sin lecturas (4–11 enero y 30 marzo–1 abril de 2026) se dejan como NaN en el objetivo, porque el filtro de Kalman admite observaciones ausentes, las variables externas se interpolan en el tiempo.
3. **Sin fuga de información.** Se excluyen las columnas `target_*`, los retardos del objetivo y `P_eolica_MW`, `P_solar_MW` con sus variables intermedias. Las variables meteorológicas se usan **retardadas**: 1 hora para el modelo a 1 h y 24 horas para el de 24 h. El calendario (`es_festivo`, `es_fin_de_semana`) se conoce de antemano y no se retarda.
4. **Sin transformación.** La amplitud de la serie no depende de su nivel (correlación media móvil / desviación móvil = 0,01), así que se trabaja en MW sin logaritmo.
5. **Órdenes.** Se eligen con ACF y PACF y se comparan cuatro candidatos por AIC y error (`resultados/tablas/01_comparacion_candidatos_train.csv`).

## Hiperparámetros del modelo final

| Parámetro | Valor |
|---|---|
| Orden regular `(p, d, q)` | `(1, 0, 0)` |
| Orden estacional `(P, D, Q, s)` | `(0, 1, 1, 24)` |
| Término constante | No (`trend=None`) |
| Variables externas | `wind_speed_kmh`, `temperature_c`, `pressure_hpa`, `precipitation_mm`, `ghi_clearsky_wm2`, `turistas_stopover_dia_medio` (retardadas), `es_festivo`, `es_fin_de_semana` |
| Escalado | `StandardScaler` ajustado solo con train |
| Optimizador | L-BFGS de statsmodels, `maxiter=500` partiendo de los parámetros ya estimados |

## División de datos

División cronológica **80 % / 20 %** sobre la serie horaria:

- Train: 02/09/2025 12:00 – 03/07/2026 19:00 UTC (7304 h)
- Test: 03/07/2026 20:00 – 17/09/2026 21:00 UTC (1826 h)

**Ojo:** esta división no es la de `../catboost/division_datos.py` (test desde el 01/07/2026) ni usa los horizontes en minutos, porque el SARIMAX trabaja con datos horarios. Las métricas son comparables en horizonte (1 h y 24 h) pero no sobre exactamente las mismas filas que los modelos que usan `division_datos.py`.

## Resultados en test

| Horizonte | MAE (MW) | RMSE (MW) | R² |
|---|---|---|---|
| 1 hora | 0,472 | 0,839 | 0,951 |
| 24 horas | 1,417 | 2,108 | 0,690 |

Detalle en `resultados/tablas/02_metricas_1h.csv` y `03_metricas_24h.csv`. En el modelo a 1 h el rendimiento en test es igual o mejor que en el último tramo de train (MAE 0,485, RMSE 0,995, R² 0,935), así que no hay sobreajuste. El modelo a 24 h solo conoce la meteorología de hace un día, por eso el error es bastante mayor: acierta el ciclo diario pero no las diferencias de un día a otro.

## Cómo cargar el modelo y predecir

Los `.pkl` **no** contienen el objeto completo de statsmodels (con los resultados del filtro pesaba más de 3 GB por modelo y no se puede subir a GitHub). Contienen un diccionario con los parámetros estimados, la especificación del modelo, el escalador, la lista de columnas y el historial de datos. `predecir_sarimax.py` reconstruye el modelo a partir de eso y da las mismas predicciones que el modelo original (se comprobó que la diferencia es 0).

```python
from predecir_sarimax import cargar_modelo, predecir

modelo = cargar_modelo("resultados/modelos/sarimax_1h.pkl")
print(modelo["columnas_exog"])      # columnas que hay que pasar, sin escalar
print(modelo["lag_exog_horas"])     # retardo de las variables meteorológicas (1 o 24 h)

# exog_futuro: DataFrame con esas columnas y una fila por hora a predecir
pred = predecir(modelo, exog_futuro)
```

## Dependencias

Versiones con las que se entrenó y se guardó (un `.pkl` puede fallar al cargarse con versiones muy distintas):

- Python 3.14
- statsmodels 0.15.0
- pandas 3.0.2
- scikit-learn 1.9.1
- joblib 1.6.0
- matplotlib

El notebook lee `dataset_modelo_5min.csv`; en este repositorio el dataset está en `ETL/TransformadasYCalculadas/dataset_modelo_5min.csv.gz`, así que hay que ajustar la ruta de lectura al ejecutarlo desde esta carpeta.
