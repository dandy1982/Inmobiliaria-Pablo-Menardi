import os.path
import sys
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SHEET_ID = '1sRarSymMq-FABYBQtFTrj00j4ghgWZI2HCn6-P-Qb_I'
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

# Mapeos de códigos del Sistema Pablo Menardi
MAP_OP = {
    "Venta": "V",
    "Alquiler": "A",
    "Alquiler Temporario": "T",
    "Permuta": "P",
    "Loteo": "L"
}

MAP_TIPO = {
    "Casa": "CS",
    "Departamento": "DT",
    "Dúplex": "DX",
    "Terreno/Lote": "TR",
    "Local Comercial": "LC",
    "Galpón": "GP",
    "Oficina": "OF",
    "Campo": "CP"
}

def authenticate():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            print("ERROR: Token no encontrado.")
            sys.exit(1)
    return creds

def get_id_code(op, tipo, count):
    # Obtener siglas o usar inicial si no está en el mapa
    p1 = MAP_OP.get(op, "X")
    p2 = MAP_TIPO.get(tipo, "XX")
    # Generar código con 3 dígitos (ej: 001)
    return f"{p1}-{p2}-{count:03d}"

def process_sheet(service, sheet_name):
    print(f"[*] Procesando hoja: {sheet_name}")
    
    # Leer columnas B, C y D (para ver Título, Operación y Tipo)
    read_range = f"'{sheet_name}'!B2:D100"
    result = service.spreadsheets().values().get(spreadsheetId=SHEET_ID, range=read_range).execute()
    rows = result.get('values', [])

    if not rows:
        print(f"[-] No hay datos en '{sheet_name}'.")
        return

    update_values = []
    counter = 1
    
    for row in rows:
        # row[0] es Titulo, row[1] es Operacion, row[2] es Tipo
        if len(row) >= 3:
            titulo = row[0]
            op = row[1]
            tipo = row[2]
            
            if titulo and op and tipo:
                new_id = get_id_code(op, tipo, counter)
                update_values.append([new_id])
                counter += 1
            else:
                update_values.append([""]) # Vacío si faltan datos
        else:
            update_values.append([""])

    if update_values:
        # Escribir en la Columna A
        write_range = f"'{sheet_name}'!A2:A{len(update_values) + 1}"
        body = {'values': update_values}
        service.spreadsheets().values().update(
            spreadsheetId=SHEET_ID,
            range=write_range,
            valueInputOption="RAW",
            body=body
        ).execute()
        print(f"[OK] IDs actualizados en '{sheet_name}' (Total: {len(update_values)})")

def main():
    creds = authenticate()
    service = build('sheets', 'v4', credentials=creds)

    process_sheet(service, "Destacados")
    process_sheet(service, "Catalogo General")

if __name__ == '__main__':
    main()
