import pandas as pd
import os
import re

def clean_text(text):
    """Limpia el texto de caracteres no deseados y espacios extra."""
    if isinstance(text, str):
        text = re.sub(r'^Al\s+', '', text)
        return ' '.join(text.split())
    return text

def process_data_table(df, banco, fecha, moneda):
    """Procesa una tabla de datos para extraer las filas con el formato requerido."""
    header = df.iloc[0]
    data = df[1:]
    data.columns = header
    
    required_cols = ['MONETARIOS VALOR', 'DE AHORRO VALOR', 'A PLAZO VALOR']
    if not all(col in data.columns for col in required_cols):
        print(f"Debug - Faltan columnas requeridas en la tabla de {moneda}. Se omitirá.")
        return pd.DataFrame()

    processed_data = data[required_cols].copy()
    processed_data.rename(columns={
        'MONETARIOS VALOR': 'Monetario Valor',
        'DE AHORRO VALOR': 'De ahorro valor',
        'A PLAZO VALOR': 'A plazo valor'
    }, inplace=True)
    
    processed_data['Banco'] = banco
    processed_data['Fecha'] = fecha
    processed_data['Moneda'] = moneda
    
    final_order = ['Banco', 'Fecha', 'Moneda', 'Monetario Valor', 'De ahorro valor', 'A plazo valor']
    return processed_data[final_order]


# --- Script Principal ---

input_folder = r"C:\Users\marvi\Analisis de datos\data"
output_folder = r"C:\Users\marvi\Analisis de datos\clean"
os.makedirs(output_folder, exist_ok=True)

all_data = []

print("Iniciando la unificación de archivos...")

for filename in os.listdir(input_folder):
    if filename.lower().endswith(".xls"):
        print(f"Procesando archivo: {filename}")
        input_path = os.path.join(input_folder, filename)

        try:
            tables = pd.read_html(input_path)
            
            if len(tables) >= 5:
                df_encabezado = tables[0]
                banco = clean_text(df_encabezado.iloc[0, 0])
                fecha = clean_text(df_encabezado.iloc[2, 0])

                df_quetzales = process_data_table(tables[1], banco, fecha, "Quetzales")
                df_dolares = process_data_table(tables[4], banco, fecha, "Dolares")
                
                all_data.append(df_quetzales)
                all_data.append(df_dolares)
                
            else:
                print(f"Advertencia: El archivo {filename} no contiene las 5 tablas esperadas. Se omitirá.")
                continue

        except Exception as e:
            print(f"Error: No se pudo procesar {filename}. Razón: {e}")
            continue

if all_data:
    final_df = pd.concat(all_data, ignore_index=True)
    
    if final_df.empty:
        print("\nAdvertencia: El DataFrame final está vacío. El archivo de salida estará en blanco.")
    
    output_path = os.path.join(output_folder, "reporte_unificado.xlsx")
    try:
        final_df.to_excel(output_path, index=False)
        print(f"\n¡Éxito! Se ha creado el archivo 'reporte_unificado.xlsx' en la carpeta 'clean'.")
        print(f"El reporte contiene datos de {len(all_data)/2:.0f} archivos.")
    except Exception as e:
        print(f"\nError: No se pudo guardar el archivo Excel final. Razón: {e}")
else:
    print("\nNo se encontraron datos para procesar.")

print("Proceso de unificación terminado.")



