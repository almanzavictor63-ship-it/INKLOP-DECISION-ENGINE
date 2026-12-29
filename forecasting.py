
import pandas as pd
import datetime as dt
import numpy as np
from sklearn.impute import SimpleImputer #Transfrom empties in median
from sklearn.preprocessing import OneHotEncoder #Tranform word in 0 or 1
from sklearn.compose import ColumnTransformer #Distribuit variables 
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
def construir_tabla_maestra(data: dict[str, pd.DataFrame])-> pd.DataFrame:
    #1. Agarramos la tabla de Publicaciones (tiene id, platform, duration, published_at, views, likes...)
    Publicaciones = data["Publicaciones"].copy()
    #2. La cruzamos con Entregas_de_Contenido (usando post_id) para saber a qué campaign_id pertenece cada video.
    Entregas_de_Contenido = data["Entregas_de_Contenido"].copy()
    #3. La cruzamos con Campañas (usando campaign_id) para traer cpm, total_budget, minimum_payment, maximum_payment.
    Campanas = data["Campañas"].copy()
    #4. La cruzamos con Rubros_de_Campañas (usando campaign_id) para traer la category (rubro).
    Rubros_de_campanas = data["Rubros_de_campañas"].copy()
    #5. La cruzamos con Liquidaciones_Pagos (usando submission_id) para traer platform_fee_rate y engagement_threshold reales.
    Liquidaciones_Pagos = data["Liquidaciones_Pagos"].copy()
    #6. De la fecha published_at sacamos: mes, dia_semana y trimestre (estacionalidad).
    tiempos = data["Tiempos"].copy()
    # Le quitamos la hora a published_at para que coincida exacto con Date de Dim_Date
    tabla_maestra["fecha_solo_dia"] = tabla_maestra["published_at"].dt.normalize()
    #Uniendo
    tabla_maestra = pd.merge(
        tabla_maestra,
        tiempos[["Date", "Mes Nro", "Día Semana", "Trimestre Nro"]],
        left_on="fecha_solo_dia",
        right_on="Date",
        how="left"
    )
    tabla_maestra=pd.merge(
        Publicaciones,
        Entregas_de_Contenido,
        left_on= "id",
        right_on= "post_id",
        how="left",
        suffixes=("","_entregas")
    )

    tabla_maestra=pd.merge(
        tabla_maestra,
        Campanas,
        left_on="campaign_id",
        right_on="id",
        how="left"
        suffixes=("","_campana")
    )
    

    tabla_maestra=pd.merge(
        tabla_maestra,
        Rubros_de_campanas,
        left_on="campaign_id",
        right_on="id_campaign",
        how="left"
        suffixes=("","_rubro")
    )

    tabla_maestra=pd.merge(
        tabla_maestra,
        Liquidaciones_Pagos[("submission_id", "platform_fee_rate","engagement_treshold")]
        left_on="id_entrega"
        right_on="submission_id"
        how="left"
    )

   # Renombramos a nombres cómodos para el modelo de ML (opcional, o usas los originales)
    tabla_maestra = tabla_maestra.rename(columns={
        "Mes Nro": "mes",
        "Día Semana": "dia_semana",
        "Trimestre Nro": "trimestre"
    })
    #7. Quitamos filas que no tengan views válidas (nulas) o que hayan sido rechazadas si no aplican.
    tabla_maestra = tabla_maestra.dropna(subset=["views"])
    #8. DEVOLVEMOS esa "sábana única" de datos ya lista para Machine Learning.
    return tabla_maestra

def preparar_datos(vistas: pd.DataFrame)-> tuple[pd.DataFrame, pd.Series, pd.Series]:
    df = vistas.copy()
    #1. Ordenamos toda la tabla por fecha (de la más antigua a la más reciente).
    df = df.sort_values(by="published_at", ascending=True).reset_index(drop=True)
    #2. Guardamos en "X" SOLO las columnas que conocemos ANTES de que el video tenga vistas:
    columnas_x =  ["platform", "duration", "category", "cpm", "total_budget", "minimum_payment", "maximum_payment", "mes", "dia_semana", "trimestre"]
    x = df[columnas_x]
    #3. Guardamos en "y" la columna que queremos predecir:
    y = np.logip = (df["views"])
    #(Nota técnica: le aplicamos log1p a "views" para que un video muy viral no vuelva loco al modelo).
    #4. Guardamos también las columnas de "fechas" para no mezclar pasado con futuro.
    fechas = df["published_at"]
    return x, y, fechas

def dividir_pasado_futuro(X:pd.DataFrame, y:pd.Series, fechas:pd.Series)-> tuple [pd.DataFrame, pd.DataFrame,pd.Series, pd.Series]: #Hacemos el test   80/20
    #1. Calculamos el punto de corte del 80% de las filas (las más antiguas).
    corte = int(len(X)*0.8)
    #2. El primer 80% será el cuaderno de estudio del modelo: X_train, y_train.
    x_pasado = X.iloc[:corte]
    x_futuro = X.iloc[:corte]
    #3. El último 20% (las más recientes) será el examen final que el modelo nunca ha visto: X_test, y_test.
    y_pasado = y.iloc[corte:]
    y_futuro = y.iloc[corte:]
    #4. DEVOLVEMOS X_train, X_test, y_train, y_test.
    return x_pasado, x_futuro, y_pasado, y_futuro

def entrenar_modelo(X_train: pd.DataFrame, y_train: pd.Series)-> tuple[pd.DataFrame, pd.DataFrame, pd.Series]: #Preparamos el modelo 
    #1. Le decimos al sistema qué columnas son números (duration, cpm, total_budget...) #Separamos numeros de texto
       #y cuáles son texto/categorías (platform, category, mes...).
    Numeros = ["duration", "cpm", "total_budget","minimum_payment", "maximum_payment"]
    Textos_y_Categorias = ["platform", "category", "mes","dia_semana","trimestre"]
    """
    2. Armamos un "Pipeline" (una tubería automática):
       - Para los números: si falta algún dato, rellenarlo con la mediana.
       - Para los textos: convertirlos en columnas de 0 y 1 (One-Hot Encoding) para que el modelo entienda matemáticas.
       - Al final de la tubería, conectamos un algoritmo de árboles (ej. RandomForestRegressor).
    """
    Procesar = ColumnTransformer(
        transformers=[
            ("num",SimpleImputer(strategy="median"),Numeros),
            ("cat", OneHotEncoder(handle_unknown="ignore"), Textos_y_Categorias)
        ]
    )

    modelo = Pipeline(
        steps=[
            ("preprocesamiento", Procesar),
            ("modeling",RandomForestRegressor(n_estimators=100, random_state=42))
        ]
    )
    
    #3. Le damos la orden de estudiar: modelo.fit(X_train, y_train).
    modelo.fit(X_train, y_train)
    #4. DEVOLVEMOS el modelo ya entrenado.
    return modelo
"""
FUNCIÓN evaluar_modelo(modelo, X_test, y_test): #Evaluamos el modelo 
    1. Le pedimos al modelo que prediga las vistas del 20% que nunca vio -> y_pred.
    2. Si antes usamos log1p, ahora revertimos la transformación (expm1) para volver a vistas reales.
    3. Comparamos y_pred contra las vistas reales (y_test) y sacamos 3 notas:
       - MAE: "En promedio, el modelo se equivoca por ±X vistas".
       - RMSE: "Qué tanto le pesan los errores grandes (videos muy virales)".
       - R²: "Qué porcentaje del comportamiento de las vistas logra explicar el modelo".
    4. DEVOLVEMOS un diccionario con esas 3 métricas y una tablita de Real vs. Predicho (para graficar en Streamlit).

FUNCIÓN proyectar_finanzas(views_predichas, cpm, platform_fee_rate, min_pay, max_pay): #Proyectamos los resultados
    1. Calculamos el pago bruto teórico por CPM:
       gross_payment = (views_predichas / 1000) * cpm
    2. Aplicamos los topes del negocio (igual que en tus reglas reales):
       Si gross_payment es menor que min_pay -> ajustar según regla / engagement_threshold.
       Si gross_payment es mayor que max_pay -> dejarlo en max_pay.
    3. Calculamos cuánto gana Inklop:
       inklop_platform_revenue = gross_payment * platform_fee_rate
    4. Calculamos cuánto gana el creador:
       creator_net_earnings = gross_payment - inklop_platform_revenue
    5. DEVOLVEMOS un diccionario claro con:
       {views_esperadas, gross_payment, inklop_platform_revenue, creator_net_earnings}

FUNCIÓN run_forecasting(data):
    1. tabla = construir_tabla_maestra(data)
    2. X, y, fechas = preparar_X_y(tabla)
    3. X_train, X_test, y_train, y_test = dividir_en_pasado_y_futuro(X, y, fechas)
    4. modelo = entrenar_modelo(X_train, y_train)
    5. metricas, comparacion = evaluar_modelo(modelo, X_test, y_test)
    6. DEVOLVER modelo, metricas, comparacion
"""

