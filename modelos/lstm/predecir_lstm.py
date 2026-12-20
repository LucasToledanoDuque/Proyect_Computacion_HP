"""
Carga y uso del LSTM del Gemelo Digital de Aruba.

    from predecir_lstm import cargar, predecir
    paquete, modelos = cargar()
    prediccion_mw = predecir(paquete, modelos, historial, "1 hora")

`historial` es un DataFrame con las ultimas 12 filas consecutivas (una cada 5 minutos)
y las mismas variables de entrada que division_datos.variables_modelo.
"""
from pathlib import Path

import joblib
import numpy as np
import torch
from torch import nn

RUTA_MODELO = Path(__file__).resolve().parent / "resultados" / "modelos" / "lstm_horizontes.pkl"


class LSTMModelo(nn.Module):
    def __init__(self, n_variables, hidden=64, capas=1, dropout=0.0):
        super().__init__()
        self.lstm = nn.LSTM(n_variables, hidden, num_layers=capas, batch_first=True,
                            dropout=dropout if capas > 1 else 0.0)
        self.salida = nn.Linear(hidden, 1)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.salida(out[:, -1, :]).squeeze(-1)


def cargar(ruta=RUTA_MODELO):
    """Devuelve el paquete (configuracion, escaladores...) y un modelo por horizonte."""
    paquete = joblib.load(ruta)
    cfg = paquete["config"]
    modelos = {}
    for etiqueta, d in paquete["horizontes"].items():
        m = LSTMModelo(len(paquete["variables"]), cfg["hidden"], cfg["capas"], cfg["dropout"])
        m.load_state_dict(d["state_dict"])
        m.eval()
        modelos[etiqueta] = m
    return paquete, modelos


def predecir(paquete, modelos, historial, horizonte="1 hora"):
    """Prediccion en MW para el horizonte indicado, a partir de las ultimas L filas."""
    L = paquete["config"]["L"]
    if len(historial) < L:
        raise ValueError(f"Hacen falta al menos {L} filas de historial")
    ventana = historial[paquete["variables"]].tail(L)
    d = paquete["horizontes"][horizonte]
    X = d["escalador"].transform(ventana).astype(np.float32)[None, :, :]
    with torch.no_grad():
        y = modelos[horizonte](torch.from_numpy(X)).item()
    return y * d["sd"] + d["mu"]
