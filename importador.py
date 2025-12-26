import pandas as pd 

def leer_archivo_excel(ruta_archivo):
    """
    """
    try:
        if ruta_archivo.endswith('.csv'):
            df = pd.read_csv(ruta_archivo)
        else:
            df = pd.read_excel(ruta_archivo)

        if df.shape[1] < 2:
            return None, "El Excel debe tener al menos 2 columnas (X e Y)."
        
        return df, None

    except Exception as e:
        return None, str(e)