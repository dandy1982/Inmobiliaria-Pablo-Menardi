import os
import json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SPREADSHEET_ID = '1sRarSymMq-FABYBQtFTrj00j4ghgWZI2HCn6-P-Qb_I'

def main():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            print("Credentials are not valid or not found. Please re-authenticate.")
            return

    service = build('sheets', 'v4', credentials=creds)

    # Get spreadsheet metadata to find "Hoja 1" ID
    try:
        spreadsheet = service.spreadsheets().get(spreadsheetId=SPREADSHEET_ID).execute()
        sheet_id = None
        for sheet in spreadsheet.get('sheets', []):
            if sheet.get('properties', {}).get('title') == 'Hoja 1':
                sheet_id = sheet.get('properties', {}).get('sheetId')
                break
        
        if sheet_id is not None:
            requests = [{
                'updateSheetProperties': {
                    'properties': {
                        'sheetId': sheet_id,
                        'title': 'Destacados'
                    },
                    'fields': 'title'
                }
            }]
            body = {'requests': requests}
            service.spreadsheets().batchUpdate(spreadsheetId=SPREADSHEET_ID, body=body).execute()
            print(f"Hoja 1 renombrada a 'Destacados' exitosamente.")
        else:
            print("No se encontró la hoja 'Hoja 1'. Buscando 'Destacados'...")
            for sheet in spreadsheet.get('sheets', []):
                if sheet.get('properties', {}).get('title') == 'Destacados':
                    print("La hoja 'Destacados' ya existe.")
                    return
            print("No se encontró la hoja para renombrar.")

    except Exception as e:
        print(f"Ocurrió un error: {e}")

if __name__ == '__main__':
    main()
