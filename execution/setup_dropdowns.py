import os.path
import sys
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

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
            print("ERROR: Token no encontrado. Ejecuta primero create_real_estate_db.py.")
            sys.exit(1)
    return creds

def create_validation_request(sheet_id, start_row, end_row, start_col, end_col, values):
    return {
        "setDataValidation": {
            "range": {
                "sheetId": sheet_id,
                "startRowIndex": start_row,
                "endRowIndex": end_row,
                "startColumnIndex": start_col,
                "endColumnIndex": end_col
            },
            "rule": {
                "condition": {
                    "type": "ONE_OF_LIST",
                    "values": [{"userEnteredValue": v} for v in values]
                },
                "showCustomUi": True,
                "strict": True
            }
        }
    }

def main():
    creds = authenticate()
    service = build('sheets', 'v4', credentials=creds)

    # Obtener IDs de las hojas
    spreadsheet = service.spreadsheets().get(spreadsheetId=SHEET_ID).execute()
    sheets_info = {s['properties']['title']: s['properties']['sheetId'] for s in spreadsheet.get('sheets', [])}

    target_sheets = ["Destacados", "Catalogo General"]
    
    dropdowns = [
        # Columna C (index 2): Operación
        {"col": 2, "options": ["Venta", "Alquiler", "Alquiler Temporario", "Permuta", "Loteo"]},
        # Columna D (index 3): Tipo
        {"col": 3, "options": ["Casa", "Departamento", "Dúplex", "Terreno/Lote", "Local Comercial", "Galpón", "Oficina", "Campo"]},
        # Columna F (index 5): Moneda - ACTUALIZADO A USD y PESOS SOLAMENTE
        {"col": 5, "options": ["USD", "PESOS"]},
        # Columna L (index 11): Estado
        {"col": 11, "options": ["Visible", "Oculto"]}
    ]

    batch_requests = []

    for sheet_title in target_sheets:
        if sheet_title in sheets_info:
            sid = sheets_info[sheet_title]
            for dd in dropdowns:
                batch_requests.append(
                    create_validation_request(sid, 1, 1000, dd["col"], dd["col"] + 1, dd["options"])
                )
            print(f"[*] Preparadas validaciones para '{sheet_title}' (Moneda simplificada)")
        else:
            print(f"[!] No se encontró la hoja '{sheet_title}'")

    if batch_requests:
        body = {"requests": batch_requests}
        service.spreadsheets().batchUpdate(spreadsheetId=SHEET_ID, body=body).execute()
        print("\n[OK] ¡Listas desplegables actualizadas! Ahora en Moneda solo verás USD y PESOS.")
    else:
        print("[!] No se realizaron cambios.")

if __name__ == '__main__':
    main()
