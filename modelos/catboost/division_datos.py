"""
División común de los datos para todos los modelos del Gemelo Digital de Aruba.

Todos los modelos del grupo deben usar este archivo para cargar los datos y
separarlos en train, validación y test. Así se entrenan y se evalúan en las
mismas condiciones y los resultados se pueden comparar en una misma tabla.

Está en modelos/catboost/. Uso desde un notebook de esta misma carpeta:

    from division_datos import cargar_datos, dividir, variables_modelo, evaluar

Desde otra carpeta de modelos/ (sarimax/, holt_winters/, lstm/):

    import sys
    sys.path.append("../catboost")
    from division_datos import cargar_datos, dividir, variables_modelo, evaluar

    datos = cargar_datos()
    train, val, test = dividir(datos, "target_P_renovable_t+1h")
    variables = variables_modelo(datos)

    modelo.fit(train[variables], train["target_P_renovable_t+1h"])
    print(evaluar(test["target_P_renovable_t+1h"], modelo.predict(test[variables])))

Reglas:
- El test (julio a septiembre de 2026) no se usa para entrenar ni para elegir
  hiperparámetros. Solo para la evaluación final.
- Los hiperparámetros se ajustan con la validación (mayo y junio de 2026)
  o con TimeSeriesSplit sobre train + validación. Nunca con una división al azar,
  porque es una serie temporal y el modelo vería el futuro.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Ruta al dataset, relativa a este archivo (funciona desde cualquier carpeta)
DATASET = Path(__file__).resolve().parent.parent.parent / "ETL" / "TransformadasYCalculadas" / "dataset_modelo_5min.csv.gz"

# Fechas de corte
INICIO_VALIDACION = "2026-05-01"
INICIO_TEST = "2026-07-01"

# Horizontes de predicción y nombre de su columna target
TARGETS = {
    "5 min": "target_P_renovable_t+5min",
    "10 min": "target_P_renovable_t+10min",
    "15 min": "target_P_renovable_t+15min",
    "20 min": "target_P_renovable_t+20min",
    "1 hora": "target_P_renovable_t+1h",
    "24 horas": "target_P_renovable_t+24h",
}

# Generación del instante actual (la quitamos solo si se quiere el conjunto A)
GENERACION_ACTUAL = ["P_eolica_MW", "P_solar_MW", "P_renovable_MW", "P_renovable_media_1h"]


def cargar_datos(ruta=DATASET):
    """Carga el dataset, crea los targets de 5 a 20 minutos y quita los huecos."""
    datos = pd.read_csv(ruta, index_col="timestamp")
    datos.index = pd.to_datetime(datos.index)

    # Hay una fila cada 5 minutos: dentro de 5 min es la fila siguiente, 10 min dos filas, etc.
    # Se calcula antes de quitar los huecos para que cada fila mire al instante correcto.
    for minutos in (5, 10, 15, 20):
        datos[f"target_P_renovable_t+{minutos}min"] = datos["P_renovable_MW"].shift(-(minutos // 5))

    return datos[datos["hay_lectura"] == 1]


def dividir(datos, objetivo):
    """Devuelve (train, val, test) para un target, quitando las filas sin target."""
    datos = datos.dropna(subset=[objetivo])
    train = datos[datos.index < INICIO_VALIDACION]
    val = datos[(datos.index >= INICIO_VALIDACION) & (datos.index < INICIO_TEST)]
    test = datos[datos.index >= INICIO_TEST]
    return train, val, test


def variables_modelo(datos, con_generacion_actual=True):
    """
    Lista de variables de entrada. Nunca incluye los targets ni hay_lectura.
    con_generacion_actual=True es el conjunto B (el que usamos); False es el conjunto A.
    """
    variables = [c for c in datos.columns if c != "hay_lectura" and not c.startswith("target_")]
    if not con_generacion_actual:
        variables = [c for c in variables if c not in GENERACION_ACTUAL]
    return variables


def evaluar(real, prediccion):
    """MAE, RMSE y R², las métricas comunes para todos los modelos."""
    return {
        "MAE (MW)": mean_absolute_error(real, prediccion),
        "RMSE (MW)": np.sqrt(mean_squared_error(real, prediccion)),
        "R²": r2_score(real, prediccion),
    }


def persistencia(df):
    """Modelo de referencia: predecir que habrá la misma generación que ahora."""
    return df["P_renovable_MW"]


if __name__ == "__main__":
    # Comprobación rápida: tamaños de cada parte y error de la persistencia por horizonte
    datos = cargar_datos()
    print(f"Variables (conjunto B): {len(variables_modelo(datos))}")
    for etiqueta, objetivo in TARGETS.items():
        train, val, test = dividir(datos, objetivo)
        mae = evaluar(test[objetivo], persistencia(test))["MAE (MW)"]
        print(f"{etiqueta:>8}: train {len(train)}, val {len(val)}, test {len(test)} | persistencia MAE test {mae:.3f}")
