"""
Modelo final del Gemelo Digital de Aruba: CatBoost para todos los horizontes.

Guarda en un solo archivo (catboost_modelo_final.pkl) los seis modelos de CatBoost,
uno por horizonte (5, 10, 15 y 20 minutos, 1 hora y 24 horas). Así la aplicación
solo tiene que cargar un archivo y elegir el horizonte que quiere predecir.

Por dentro siguen siendo seis modelos porque cada horizonte es un target distinto
y un modelo de regresión aprende a predecir uno solo. Lo que hacemos es guardarlos
juntos con todo lo necesario para usarlos.

El .pkl es un diccionario normal (no una clase propia), así que para cargarlo
solo hacen falta joblib, catboost y pandas, sin importar este archivo.

El archivo lo crea el notebook (apartado 12) con crear_modelo_final().

Uso desde la aplicación:

    from modelo_final import cargar_modelo_final, predecir, horizontes_disponibles

    paquete = cargar_modelo_final()
    horizontes_disponibles(paquete)        # ['5 min', '10 min', ..., '24 horas']
    predecir(paquete, datos, "1 hora")    # una serie con la predicción de ese horizonte
    predecir(paquete, datos)              # una tabla con todos los horizontes
"""

from pathlib import Path

import joblib
import pandas as pd

ARCHIVO_FINAL = Path(__file__).resolve().parent / "resultados" / "modelos" / "catboost_modelo_final.pkl"

PREPROCESAMIENTO = ("Generar las columnas con ETL/TransformadasYCalculadas/calcular_target.py, "
                    "quedarse con las filas con hay_lectura == 1 y pasar df[paquete['variables']]. "
                    "No hace falta escalar ni codificar nada.")


def crear_modelo_final(modelos, objetivos, variables, configuracion, versiones, destino=ARCHIVO_FINAL):
    """
    Guarda los modelos de todos los horizontes en un único archivo.
    - modelos: diccionario horizonte -> modelo entrenado
    - objetivos: diccionario horizonte -> nombre de la columna target
    """
    paquete = {
        "descripcion": "CatBoost ajustado: generación renovable de Aruba (MW) a varios horizontes",
        "horizontes": {h: {"modelo": m, "objetivo": objetivos[h]} for h, m in modelos.items()},
        "variables": list(variables),
        "configuración": configuracion,
        "preprocesamiento": PREPROCESAMIENTO,
        "versiones": versiones,
    }
    joblib.dump(paquete, destino)
    return paquete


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
    paquete = cargar_modelo_final()
    print("Modelo final:", ARCHIVO_FINAL)
    print("Horizontes:", horizontes_disponibles(paquete))
    print("Variables:", len(paquete["variables"]))
