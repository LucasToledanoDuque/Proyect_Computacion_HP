# Modelos LightGBM y MLP (Gemelo Digital de Aruba)

Esta carpeta contiene el entrenamiento, evaluación y exportación de dos modelos entrenados desde cero para predecir la generación renovable de Aruba (`P_renovable_MW`) en los 6 horizontes comunes del proyecto (5, 10, 15, 20 minutos, 1 hora y 24 horas):

- **LightGBM**: *Gradient Boosting* con crecimiento por hojas (*leaf-wise*).
- **MLP**: Red neuronal densa (*Multi-Layer Perceptron Regressor*) con escalado estándar integrado.

Ambos modelos utilizan la partición temporal estricta definida en `../catboost/division_datos.py`.

## Contenido de la carpeta

- `lightgbm_mlp.ipynb`: Notebook ejecutado y comentado con ajuste en validación, evaluación en test, gráficas y prueba de carga.
- `resultados/figuras/`: Gráficas de predicción vs. realidad, residuos, importancia de variables, curva de pérdida y MAE por horizonte.
- `resultados/tablas/comparativa_horizontes.csv`: Métricas (MAE, RMSE, R²) en train y test comparadas con la persistencia.
- `resultados/modelos/lightgbm_horizontes.pkl`: Diccionario con los 6 pipelines de LightGBM (imputación + modelo) y la lista de variables.
- `resultados/modelos/mlp_horizontes.pkl`: Diccionario con los 6 pipelines de MLP (imputación + `StandardScaler` + modelo) y la lista de variables.

## Dependencias

Instalar las librerías necesarias (las versiones exactas quedan impresas en la primera celda del notebook):

```bash
pip install lightgbm scikit-learn pandas numpy matplotlib joblib
