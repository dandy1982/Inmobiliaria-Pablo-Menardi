"""
Script: add_catalog_sheet.py
Agrega una segunda pestaña llamada 'Catalogo General' al Google Sheet de Pablo Menardi.
Las propiedades aquí NO aparecen en Destacados del index.html sino en propiedades.html.
"""

import os.path
import sys

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
except ImportError:
    print("Error: librerías no instaladas. Ejecutar:")
    print("pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib")
    sys.exit(1)

SHEET_ID = '1sRarSymMq-FABYBQtFTrj00j4ghgWZI2HCn6-P-Qb_I'
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

def authenticate():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            print("ERROR: Ejecuta primero create_real_estate_db.py para generar el token.")
            sys.exit(1)
    return creds

def main():
    creds = authenticate()
    service = build('sheets', 'v4', credentials=creds)

    # 1. Agregar la hoja nueva 'Catalogo General'
    add_sheet_body = {
        "requests": [
            {
                "addSheet": {
                    "properties": {
                        "title": "Catalogo General",
                        "gridProperties": {
                            "rowCount": 1000,
                            "columnCount": 14
                        }
                    }
                }
            }
        ]
    }

    response = service.spreadsheets().batchUpdate(
        spreadsheetId=SHEET_ID, body=add_sheet_body
    ).execute()

    new_sheet_id = response['replies'][0]['addSheet']['properties']['sheetId']
    print(f"[*] Hoja 'Catalogo General' creada. ID interno: {new_sheet_id}")

    # 2. Cargar las mismas cabeceras que la hoja principal
    headers = [[
        "ID", "Título de Propiedad", "Operación (Venta/Alquiler)",
        "Tipo Inmueble (Casa/Depto/Lote)", "Precio", "Moneda (USD/ARS)",
        "Ubicación Completa", "Habitaciones (Ambientes)", "Baños",
        "Metros Cuadrados (m²)", "Características Adicionales",
        "Estado (Visible/Oculta)", "Drive de Fotos", "Enlace a Foto Principal"
    ]]

    # Ejemplo orientativo para ayudar al usuario a entender el formato
    example_row = [
        "CA-001", "Casa en Barrio Norte Ejemplo", "Venta", "Casa",
        "75000", "USD", "Barrio Norte, Villa María", "3",
        "2", "180", "Jardín, Garaje", "Visible", "", "id_foto_aqui"
    ]
    headers.append(example_row)

    service.spreadsheets().values().update(
        spreadsheetId=SHEET_ID,
        range="'Catalogo General'!A1:N2",
        valueInputOption="RAW",
        body={'values': headers}
    ).execute()

    print("[*] Encabezados y fila de ejemplo cargados.")
    print("\n==================================================================================")
    print(" ✓ HOJA 'CATALOGO GENERAL' LISTA. Accede aquí:")
    print(f"  https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit#gid={new_sheet_id}")
    print("==================================================================================")
    print("  → Agrega propiedades en esta hoja (Estado = 'Visible' para que aparezcan)")
    print("  → Las propiedades de esta hoja se mostrarán SOLO en propiedades.html")
    print("  → Las propiedades de 'Hoja 1' (Destacadas) se muestran SOLO en index.html")
    print("==================================================================================")

if __name__ == '__main__':
    main()
