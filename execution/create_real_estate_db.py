import os.path
import sys

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
except ImportError:
    print("Error: Librerías de Google no instaladas.")
    print("Por favor, ejecuta: pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib")
    sys.exit(1)

# Permisos requeridos para crear Sheets y Carpetas en Drive
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets', 
    'https://www.googleapis.com/auth/drive'
]

def authenticate_google_apis():
    creds = None
    # El archivo token.json almacena los tokens de acceso y actualización de la autenticación
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
    # Si no hay credenciales (o son inválidas), forzamos inicio de sesión en el navegador
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                print("======================================================================")
                print(" ERROR: ARCHIVO 'credentials.json' NO ENCONTRADO.")
                print("======================================================================")
                print("Para autorizar a este script a crear la Base de Datos:")
                print("1. Ve a Google Cloud Console (https://console.cloud.google.com/)")
                print("2. Crea un proyecto y habilita 'Google Drive API' y 'Google Sheets API'")
                print("3. Crea un ID de Cliente OAuth (tipo Desktop/App de Escritorio)")
                print("4. Descarga el archivo JSON y renombralo exactamente a 'credentials.json'")
                print("5. Colócalo en la misma carpeta donde ejecutas esto")
                print("======================================================================")
                sys.exit(1)
                
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
            
        # Guardamos la autenticación para no tener que iniciar sesión en Chrome la próxima vez
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
            
    return creds

def create_google_drive_folder(drive_service, folder_name):
    # Definir propiedades del nuevo directorio en Google Drive
    file_metadata = {
        'name': folder_name,
        'mimeType': 'application/vnd.google-apps.folder'
    }
    
    file = drive_service.files().create(body=file_metadata, fields='id, webViewLink').execute()
    folder_id = file.get('id')
    folder_url = file.get('webViewLink')
    
    print(f"[*] Carpeta creada en Google Drive: '{folder_name}'")
    print(f"    ID: {folder_id}")
    print(f"    URL: {folder_url}")
    
    # Hacer la carpeta pública para que cualquiera con el enlace (La web de la inmobiliaria) 
    # pueda cargar las imágenes de las propiedades
    permission = {
        'type': 'anyone',
        'role': 'reader',
    }
    drive_service.permissions().create(fileId=folder_id, body=permission).execute()
    print("[*] Permisos de la carpeta actualizados: 'Cualquier usuario con el enlace puede leer'")
    
    return folder_id, folder_url

def create_google_sheet(sheets_service, title, folder_url):
    # Generar la tabla de cálculo
    spreadsheet = {
        'properties': {
            'title': title
        }
    }
    
    spreadsheet = sheets_service.spreadsheets().create(body=spreadsheet, fields='spreadsheetId,spreadsheetUrl').execute()
    spreadsheet_id = spreadsheet.get('spreadsheetId')
    spreadsheet_url = spreadsheet.get('spreadsheetUrl')
    
    print(f"\n[*] Panel Administrativo (Sheet) creado: '{title}'")
    print(f"    ID: {spreadsheet_id}")
    print(f"    URL: {spreadsheet_url}")
    
    # Inicializar columnas de la Base de Datos Inmobiliaria
    values = [
        ["ID", "Título de Propiedad", "Operación (Venta/Alquiler)", "Tipo Inmueble (Casa/Depto/Lote)", 
         "Precio", "Moneda (USD/ARS)", "Ubicación Completa", "Habitaciones (Ambientes)", 
         "Baños", "Metros Cuadrados (m²)", "Características Adicionales (Piscina/Cochera)", 
         "Estado (Visible/Oculta)", f"Drive de Fotos ({folder_url})", "Enlace a Foto Principal"]
    ]
    
    # Pre-cargar una propiedad de ejemplo como guía para el usuario
    values.append([
        "PR-001", "Dúplex Solares del Norte Ejemplo", "Venta", "Dúplex", 
        "98000", "USD", "Solares del Norte, Villa María", "3", 
        "2", "120", "Patio, Cochera Abierta", "Visible", "", "id_de_la_foto_en_drive"
    ])
    
    body = {
        'values': values
    }
    
    # Volcar la data a la hoja "Sheet1" en el rango A1:N2
    sheets_service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id, range="A1:N2",
        valueInputOption="RAW", body=body).execute()
        
    print("[*] Tablas de la base de datos de propiedades inicializadas con éxito y pre-formateadas.")
    return spreadsheet_id, spreadsheet_url

def main():
    print("Iniciando conexión con Google Cloud Platform...")
    creds = authenticate_google_apis()
    
    drive_service = build('drive', 'v3', credentials=creds)
    sheets_service = build('sheets', 'v4', credentials=creds)
    
    print("\n---------------------------------------------------------")
    print(" CREANDO INFRAESTRUCTURA INMOBILIARIA - PABLO MENARDI")
    print("---------------------------------------------------------")
    
    # 1. Crear carpeta en Drive para propiedades
    folder_id, folder_url = create_google_drive_folder(drive_service, "📸 Pablo Menardi - Fotos Propiedades")
    
    # 2. Crear Google Sheet
    sheet_id, sheet_url = create_google_sheet(sheets_service, "📊 Base de Datos de Inmuebles - Pablo Menardi", folder_url)
    
    print("\n==================================================================================")
    print(" ✓ PROCESO COMPLETADO EXITOSAMENTE. ENTREGAR ESTOS ENLACES AL CLIENTE: ")
    print("==================================================================================")
    print(f"-> Panel de Control (Google Sheets): {sheet_url}")
    print(f"-> Archivos y Fotos (Google Drive):  {folder_url}")
    print("==================================================================================")

if __name__ == '__main__':
    main()
