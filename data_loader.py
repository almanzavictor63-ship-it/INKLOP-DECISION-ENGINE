#LIBRERIAS
import pandas as pd 
from pathlib import Path
#UBICACION DE LOS CSV
DATA = Path(__file__).resolve().parent/"data"
SEP = ";"

TABLES = {
    "Tiempos" : "Dim_Date.csv",
    "Embudo-Operativo" : "Dim_Embudo_Operativo.csv",
    "Estructura_ERI" : "Dim_Estructura_ERI.csv",
    "Campañas" : "Dim-Campañas.csv",
    "Creadores_de_Contenido" : "Dim-Creadores de Contenido.csv",
    "Cuentas_de_redes_sociales" : "Dim-Cuentas de Redes Sociales.csv",
    "Marcas_Clientes" : "Dim-Marcas Clientes.csv",
    "Publicaciones" : "Dim-Publicaciones.csv",
    "Rubros_de_Campañas" : "Dim-Rubros de Campañas.csv",
    "Billeteras_Saldos" : "Fact-Billeteras y Saldos.csv",
    "Entregas_de_Contenido" : "Fact-Entregas de Contenido.csv",
    "Gastos_Operativos" : "Fact-Gastos_Operativos.csv",
    "Liquidaciones_Pagos" : "Fact-Liquidaciones y Pagos.csv",
    "Metricas_de_Publicaciones" : "Fact-Métricas de Publicaciones.csv"
}


#funcion que cargue los csv
def load_data(filename:str) -> pd.DataFrame:
    ruta = DATA / filename
    return pd.read_csv(ruta, sep=SEP, encoding="utf-8", low_memory=False)

def clean_data_date(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_data_mantener = [
                "Date",
                "Año",
                "Trimestre Nro",
                "Trimestre",
                "Año-Trimestre",	
                "Mes Nro",
                "Mes Nombre",
                "Mes Corto",
                "Año-Mes Nro",
                "Año-Mes",
                "Semana Nro",
                "Di­a Nro",
                "Di­a Semana",
                "Di­a Nombre"
        ]
    df = df[Columnas_data_mantener]
    #Transform date to datetime
    df["Date"] = pd.to_datetime(df["Date"],errors="coerce")  #coerce if there are some weird data   
    return df

def clean_data_campanas(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_campanas_mantener = [
                "id",
                "business_id",	
                "title",
                "cpm",
                "minimum_payment",
                "maximum_payment",
                "campaign_status",	
                "payment_status",	
                "creator_type",
                "has_instagram",	
                "has_tiktok",	
                "is_kick",	
                "is_private",	
                "duration_min",	
                "duration_max",	
                "total_budget",	
                "total_payment"
    ]
    df = df[df["campaign_status"] != "DRAFT"]
    df = df[df["creator_type"] != "CLIPPER"]
    df = df[Columnas_campanas_mantener]
    return df

def clean_data_creadores_de_contenido(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_creadores_de_contenido_mantener = [
            "id",
        	"status",
            "country",
            "username"
    ]
    df = df[Columnas_creadores_de_contenido_mantener]
    return df
def clean_data_cuentas_redes_sociales(df: pd.DataFrame)->pd.DataFrame:
    df = df.copy()
    Columnas_cuentas_redes_sociales_mantener = [
            "id",
            "user_id",
            "platform", 
            "link"
    ]
    df = df[Columnas_cuentas_redes_sociales_mantener]
    return df
def clean_data_marcas_clientes(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_marcas_clientes_mantener = [
        "id",
        "user_id",
        "business_name"
    ]
    df = df[Columnas_marcas_clientes_mantener]
    return df
def clean_data_publicaciones(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_publicaciones_mantener = [
        "id",
        "platform",
        "url",
        "duration",
        "status",
        "published_at",
        "views",
        "likes",
        "shares",
        "comments",	
        "bookmarks"
    ]
    for col in ["views","likes","shares","comments","bookmarks"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").clip(lower=0)
    df["published_at"] = pd.to_datetime(df["published_at"], errors="coerce")
    df = df[Columnas_publicaciones_mantener]
    return df

def clean_data_rubros_de_campaña(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_rubros_de_campaña_mantener = [
            "id",
            "id_campaign",
            "category"
        ]
    df = df[Columnas_rubros_de_campaña_mantener]
    return df

def clean_data_billeteras_saldos(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_billeteras_saldos_mantener = [
        "id",
        "user_id"
    ]
    df = df[Columnas_billeteras_saldos_mantener]
    return df
def clean_data_entregas_contenido(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_entregas_contenido_mantener = [
        "id",
        "campaign_id",	
        "post_id",
        "delivery_outcome",	
        "Motivo de Rechazo"
    ]
    df = df[Columnas_entregas_contenido_mantener]
    return df
def clean_data_gastos_operativos(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_gastos_operativos_mantener = [
        "Categoria",	
        "Subcategoria",	
        "Concepto",
        "Monto_PEN"
    ]
    df = df[Columnas_gastos_operativos_mantener]
    return df
def clean_data_Liquidaciones_pagos(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_liquidaciones_pagos_mantener = [
        "id",
        "submission_id",	
        "gross_payment",	
        "platform_fee_rate",	
        "inklop_platform_revenue",	
        "creator_net_earnings",	
        "views",
        "likes",
        "comments",	
        "share_count",
        "bookmarks",
        "engagement_threshold",	
        "payment_status"
    ]
    df = df[Columnas_liquidaciones_pagos_mantener]
    return df
def clean_data_Metricas_publicaciones(df: pd.DataFrame)-> pd.DataFrame:
    df = df.copy()
    Columnas_metricas_publicaciones_mantener = [
        "id",
        "post_id",
        "views",
        "likes",
        "shares",
        "comments",
        "bookmarks"
    ]
    for col in ["views","likes","shares","comments","bookmarks"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").clip(lower=0)
    df = df[Columnas_metricas_publicaciones_mantener]
    return df
    #funcion para limpiar cada csv
def load_all_data() -> dict[str, pd.DataFrame]:
    # 1. Cargar los 14 CSV crudos
    data = {apodo: load_data(archivo) for apodo, archivo in TABLES.items()}

    # 2. Pasar cada tabla por su función de limpieza
    data["Tiempos"] = clean_data_date(data["Tiempos"])
    data["Campañas"] = clean_data_campanas(data["Campañas"])
    data["Creadores_de_Contenido"] = clean_data_creadores_de_contenido(data["Creadores_de_Contenido"])
    data["Cuentas_de_redes_sociales"] = clean_data_cuentas_redes_sociales(data["Cuentas_de_redes_sociales"])
    data["Marcas_Clientes"] = clean_data_marcas_clientes(data["Marcas_Clientes"])
    data["Publicaciones"] = clean_data_publicaciones(data["Publicaciones"])
    data["Rubros_de_Campañas"] = clean_data_rubros_de_campaña(data["Rubros_de_Campañas"])
    data["Billeteras_Saldos"] = clean_data_billeteras_saldos(data["Billeteras_Saldos"])
    data["Entregas_de_Contenido"] = clean_data_entregas_contenido(data["Entregas_de_Contenido"])
    data["Gastos_Operativos"] = clean_data_gastos_operativos(data["Gastos_Operativos"])
    data["Liquidaciones_Pagos"] = clean_data_Liquidaciones_pagos(data["Liquidaciones_Pagos"])
    data["Metricas_de_Publicaciones"] = clean_data_Metricas_publicaciones(data["Metricas_de_Publicaciones"])

    # Nota: "Embudo-Operativo" y "Estructura_ERI" ya quedaron cargadas intactas en el Paso 1
    return data

if __name__ == "__main__":
    Object = load_all_data()
    for nombre, df in Object.items():
        print(f"{nombre}, {df.shape[0]} filas, {df.shape[1]} columnas")