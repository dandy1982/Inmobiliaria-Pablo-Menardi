---
name: create_real_estate_db
description: Crear base de datos para inmuebles en Google Sheets con vínculo a Google Drive.
---

# Directiva: Crear Base de Datos de Inmuebles (Google Sheets y Google Drive)

## Objetivo
Inicializar la infraestructura cloud donde el cliente almacenará y administrará sus propiedades. Se creará automáticamente un panel administrativo en Google Sheets con las columnas requeridas (Título, Precio, Ubicación, etc.) y una carpeta alojada en Google Drive (abierta para lectura) en la que se almacenarán las fotografías de los inmuebles, garantizando una conexión directa entre los datos tabulares y sus archivos adjuntos.

## Entradas requeridas
* `credentials.json`: Archivo OAuth 2.0 Client ID descargado desde Google Cloud Platform. Este archivo otorga permiso explícito para escribir en Google Drive y Google Sheets del usuario. Debe colocarse en la raíz del proyecto.

## Scripts a utilizar
* `execution/create_real_estate_db.py`: Script en Python determinista que lee el archivo de credenciales, autentica localmente y utiliza las APIs oficiales de Google v3/v4 para construir el ecosistema en la nube.

## Configuración y Dependencias
Antes de ejecutar el script, asegurarse de cumplir los pre-requisitos de librerías mediante:
```bash
pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

## Ejecución
Si el archivo `credentials.json` existe en la raíz, ejecutar:
```bash
python execution/create_real_estate_db.py
```
El script abrirá un navegador automático (`localhost`) para validar los permisos y posteriormente exportará un `token.json` para no requerir futuros inicios de sesión recurrentes.

## Salidas / Entregables
* **Panel Principal (Google Sheet)**: Documento configurado con la plantilla principal de columnas.
* **Archivos Multimedia (Google Drive)**: Carpeta creada y abierta a nivel Lector para poder visualizar las imágenes desde la página web (index.html).
* Impresión de los Enlaces en consola a ser entregados al usuario.
