"""
Modelo final del Gemelo Digital de Aruba: CatBoost para todos los horizontes.

Junta en un solo archivo (catboost_modelo_final.pkl) los seis modelos de CatBoost,
uno por horizonte (5, 10, 15 y 20 minutos, 1 hora y 24 horas). Así la aplicación
solo tiene que cargar un archivo y elegir el horizonte que quiere predecir.

Por qué siguen siendo seis modelos por dentro: cada horizonte es un target distinto
y un modelo de regresión aprende a predecir uno solo. Lo que hacemos es guardarlos
juntos con todo lo necesario para usarlos.

El .pkl es un diccionario normal (no una clase propia), así que para cargarlo
solo hacen falta joblib, catboost y pandas, sin importar este archivo.

Uso desde la aplicación:

    from modelo_final import cargar_modelo_final, predecir, horizontes_disponibles

    paquete = cargar_modelo_final()
    horizontes_disponibles(paquete)        # ['5 min', '10 min', ..., '24 horas']
    predecir(paquete, datos, "1 hora")    # una serie con la predicción de ese horizonte
    predecir(paquete, datos)              # una tabla con todos los horizontes

Para volver a crear el archivo (después de reentrenar con el notebook):

    python modelo_final.py
"""

from pathlib import Path

import joblib
import pandas as pd

CARPETA_MODELOS = Path(__file__).resolve().parent / "resultados" / "modelos"
ARCHIVO_FINAL = CARPETA_MODELOS / "catboost_modelo_final.pkl"

# Horizonte -> archivo individual que genera el notebook
ARCHIVOS_POR_HORIZONTE = {
    "5 min": "catboost_5min_final.pkl",
    "10 min": "catboost_10min_final.pkl",
    "15 min": "catboost_15min_final.pkl",
    "20 min": "catboost_20min_final.pkl",
    "1 hora": "catboost_1h_final.pkl",
    "24 horas": "catboost_24h_final.pkl",
}


def crear_modelo_final(carpeta=CARPETA_MODELOS, destino=ARCHIVO_FINAL):
    """Junta los .pkl de cada horizonte en un único archivo."""
    horizontes = {}
    variables = versiones = configuracion = None

    for horizonte, archivo in ARCHIVOS_POR_HORIZONTE.items():
        paquete = joblib.load(carpeta / archivo)

        # Todos tienen que haberse entrenado con las mismas variables, en el mismo orden
        if variables is None:
            variables, versiones = paquete["variables"], paquete["versiones"]
            configuracion = paquete["configuración"]
        elif paquete["variables"] != variables:
            raise ValueError(f"El modelo de {horizonte} usa variables distintas a las de los demás")

        horizontes[horizonte] = {"modelo": paquete["modelo"], "objetivo": paquete["objetivo"]}

    paquete_final = {
        "descripcion": "CatBoost ajustado: generación renovable de Aruba (MW) a varios horizontes",
        "horizontes": horizontes,
        "variables": variables,
        "configuración": configuracion,
        "preprocesamiento": ("Generar las columnas con ETL/TransformadasYCalculadas/calcular_target.py, "
                             "quedarse con las filas con hay_lectura == 1 y pasar df[paquete['variables']]. "
                             "No hace falta escalar ni codificar nada."),
        "versiones": versiones,
    }
    joblib.dump(paquete_final, destino)
    return paquete_final


def cargar_modelo_final(ruta=ARCHIVO_FINAL):
    """Carga el modelo final con todos los horizontes."""
    return joblib.load(ruta)


def horizontes_disponibles(paquete):
    """Lista de horizontes que se pueden predecir."""
    return list(paquete["horizontes"])


def predecir(paquete, datos, horizonte=None):
    """
    Predice la generación renovable (MW).
    - Con un horizonte ("5 min", "1 hora"...): devuelve una serie con esa predicción.
    - Sin horizonte: devuelve una tabla con una columna por horizonte.
    """
    faltan = [c for c in paquete["variables"] if c not in datos.columns]
    if faltan:
        raise ValueError(f"Faltan columnas en los datos: {faltan}")
    X = datos[paquete["variables"]]

    if horizonte is not None:
        if horizonte not in paquete["horizontes"]:
            raise ValueError(f"Horizonte no válido: {horizonte}. Opciones: {horizontes_disponibles(paquete)}")
        modelo = paquete["horizontes"][horizonte]["modelo"]
        return pd.Series(modelo.predict(X), index=datos.index, name=f"prediccion {horizonte} (MW)")

    return pd.DataFrame({h: info["modelo"].predict(X) for h, info in paquete["horizontes"].items()},
                        index=datos.index)


if __name__ == "__main__":
    paquete = crear_modelo_final()
    print("Modelo final guardado en:", ARCHIVO_FINAL)
    print("Horizontes:", horizontes_disponibles(paquete))
