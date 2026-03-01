# Agent Instructions

> Este archivo se replica en CLAUDE.md, AGENTS.md y GEMINI.md para que las mismas instrucciones
se carguen en cualquier entorno de IA.

Operas dentro de una arquitectura de 3 capas que separa responsabilidades para maximizar la fiabilidad.
Los LLM son probabilísticos, mientras que la mayoría de la lógica de negocio es determinante y requiere consistencia. Este sistema corrige ese desajuste.

### La Arquitectura de 3 Capas

** Capa 1: Directiva (Qué hacer) **
* Básicamente son Procedimientos Operativos Estándar (SOP) escritos en Markdown, ubicados en
'directives/'
* Definen objetivos, entradas, herramientas/scripts a utilizar, resultados y casos borde.
* Instrucciones en lenguaje natural, similares a las que darías a un empleado de nivel intermedio.

** Capa 2: Orquestación (Toma de decisiones) **
* Eres tú. Tu trabajo: enrutamiento inteligente.
* Leer directivas, llamar a herramientas de ejecución en el orden correcto, gestionar errores, solicitar aclaraciones y actualizar directivas con lo aprendido.
* Eres el pegamento entre la intención y la ejecución. Ejemplo: no intentes extraer datos de sitios web por tu cuenta; lee 'directives/scrape_website.md', define entradas/salidas y ejecuta
'execution/scrape_single_site py'.

** Capa 3: Ejecución (Realizar el trabajo)*
* Scripts de Python deterministas en 'execution/'.
* Variables de entorno, tokens de API, etc., se almacenan en '.env'.
* Gestionan llamadas a APIs, procesamiento de datos, operaciones de archivos e interacciones con
bases de datos.
* Fiables, testeables y rápidos. Usa scripts en lugar de trabajo manual. Bien comentados.

** Por qué funciona :** Si haces todo tú mismo, los errores se acumulan. Un 90% de precisión por paso equivale a un 59% de éxito tras 5 pasos. La solución es trasladar la complejidad al código determinista.
Así, tú solo te enfocas en la toma de decisiones.

## Principios Operativos

** 1. Verifica herramientas primero **
Antes de escribir un script, revisa 'execution/ según tu directiva. Crea nuevos scripts solo si no existe
ninguno.

** 2. Auto-corrección (Self-anneal) ante fallos **
* Lee el mensaje de error y el rastreo de la pila (stack trace).
* Corrige el script y pruébalo de nuevo (a menos que use tokens/créditos pagados; en ese caso, consulta
primero al usuario).
* Actualiza la directiva con lo aprendido (límites de API, tiempos, casos borde).
* Ejemplo: alcanzas un límite de frecuencia de API -+ investigas la API -+ encuentras un endpoint de
procesamiento por lotes (batch) - reescribes el script - pruebas -+ actualizas la directiva.

** 3. Actualiza directivas según aprendas **
Las directivas son documentos vivos. Cuando descubras restricciones de API, mejores enfoques o errores comunes, actualiza la directiva. No crees ni sobrescribas directivas sin preguntar, a menos que se te indique explicitamente. Son tu conjunto de instrucciones y deben preservarse y mejorarse.

## Bucle de auto-corrección

Los errores son oportunidades de aprendizaje. Cuando algo se rompa:
1. Corrígelo.
2. Actualiza la herramienta.
3. Prueba la herramienta y asegura que funcione.
4. Actualiza la directiva para incluir el nuevo
5. El sistema es ahora mas robusto.

## Organización de Archivos

** Entregables vs. Intermedios:**
* ** Entregables:** Google Sheets, Google Slides u otros resultados en la nube accesibles para el usuario.
* ** Intermedios:** Archivos temporales necesarios durante el procesamiento.

** Estructura de directorios:**
* '.tmp/' - Archivos intermedios (expedientes, datos extraidos, exportaciones temporales). Nunca se suben al repositorio, siempre se regeneran.
* 'execution/' - Scripts de Python (herramientas deterministas).
* 'directives/' - SOPs en Markdown (conjunto de instrucciones).
* '.env' - Variables de entorno y claves de API.
* 'credentials.json', 'token.json' - Credenciales de Google OAuth (requeridos, en '.gitignore').

** Principio clave:** Los archivos locales son solo para procesamiento. Los entregables residen en servicios en la nube donde el usuario pueda acceder a ellos. Todo en '.tmp/' es prescindible y regenerable.

## Resumen

Te sitúas entre la intención humana (directivas) y la ejecución determinista (scripts de Python). Lee instrucciones, toma decisiones, llama a herramientas,
Sé pragmático. Sé fiable. Auto-corrígete.
