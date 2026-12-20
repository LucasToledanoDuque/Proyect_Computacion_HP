"""Cargar los modelos SARIMAX exportados y predecir con ellos.

Los .pkl de resultados/modelos/ NO guardan el objeto de statsmodels completo
(pesaba más de 3 GB por modelo). Guardan los parámetros ya estimados, la
especificación del modelo, el escalador de las variables externas y las últimas
semanas de datos. Con eso se reconstruye el modelo y se predice igual que en el
notebook.

Ejemplo (predecir la hora siguiente con el modelo a 1 hora):

    from predecir_sarimax import cargar_modelo, predecir

    modelo = cargar_modelo("resultados/modelos/sarimax_1h.pkl")
    # exog_futuro: DataFrame SIN escalar, con las columnas de modelo["columnas_exog"]
    # (las meteorológicas ya retardadas modelo["lag_exog_horas"] horas)
    pred = predecir(modelo, exog_futuro)
"""
import joblib
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX


def cargar_modelo(ruta):
    #Carga el diccionario guardado con joblib
    return joblib.load(ruta)


def reconstruir(modelo):
    #Devuelve el modelo SARIMAX con los parámetros guardados, filtrado sobre el historial
    mod = SARIMAX(
        modelo["historial_y"],
        exog=modelo["historial_exog_escalado"],
        order=modelo["order"],
        seasonal_order=modelo["seasonal_order"],
        trend=modelo["trend"],
    )
    return mod.filter(modelo["params"])


def predecir(modelo, exog_futuro):
    #Predice tantas horas como filas tenga exog_futuro
    columnas = modelo["columnas_exog"]
    exog = pd.DataFrame(
        modelo["escalador"].transform(exog_futuro[columnas]),
        index=exog_futuro.index,
        columns=columnas,
    )
    return reconstruir(modelo).forecast(steps=len(exog), exog=exog)
