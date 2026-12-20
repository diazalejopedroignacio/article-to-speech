# 🎙️ Conversor de artículos a voz

[English](README.md) | **Español**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![CLI](https://img.shields.io/badge/CLI-Terminal-blue)
![Tests](https://img.shields.io/badge/Tests-23%20passed-brightgreen)
![MP3](https://img.shields.io/badge/gTTS-MP3-7C3AED)

Convierte un artículo web público en un MP3 desde la terminal. Pega una URL y el programa extrae los párrafos, elimina las referencias numéricas y genera una locución en español.

El MP3 se guarda en `audios/`, junto a `main.py`. Una vez generado, puedes escucharlo sin conexión.

## Capturas de pantalla

### Conversión de un artículo

![Título, número de palabras y ruta del MP3](screenshots/conversion.png)

### Validación de URL

![Errores de dominio, protocolo y puerto](screenshots/validation.png)

## Funcionalidades

- Admite URL HTTP y HTTPS y añade HTTPS cuando se omite el protocolo.
- Comprueba el dominio y el puerto antes de descargar la página.
- Busca párrafos primero en `<article>`, después en `<main>` y finalmente en todo el documento.
- Conserva los saltos de párrafo y corrige espacios alrededor de los signos de puntuación.
- Muestra el título y el número de caracteres y palabras antes de la conversión.
- Crea la carpeta de salida automáticamente y conserva los MP3 existentes.

## Tecnologías

| Tecnología | Uso |
| --- | --- |
| Python | Aplicación de consola |
| `urllib` | Analizar URL y descargar HTML |
| Beautiful Soup | Extraer títulos y párrafos mediante selectores CSS |
| `re` · `unicodedata` | Limpiar texto y normalizar nombres de archivo |
| gTTS | Generar locuciones en español en formato MP3 |
| `pathlib` · `datetime` | Gestionar rutas y añadir fecha y hora a los archivos |
| `unittest` · `unittest.mock` · `tempfile` | Probar sin conexión con servicios simulados y archivos temporales |

## Instalación

Necesitas **Python 3.10 o superior**. Descarga o clona el repositorio, abre una terminal en la carpeta del proyecto y ejecuta los comandos de tu sistema.

**Linux / macOS / WSL**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Las dependencias externas son `beautifulsoup4` y `gTTS`. Necesitas conexión a Internet para descargar artículos y generar audio.

## Uso

### Interfaz de consola

```bash
python main.py
```

Para la primera conversión, prueba con el artículo [Hola mundo](https://es.wikipedia.org/wiki/Hola_mundo) de Wikipedia. Pega la dirección cuando el programa la solicite y pulsa Intro.

```text
====== CONVERSOR DE ARTÍCULOS A VOZ ======
El texto del artículo se enviará a Google para generar la voz.
Introduce la URL del artículo: https://es.wikipedia.org/wiki/Hola_mundo
```

Al terminar, la terminal muestra la ruta completa del MP3. Ábrelo con tu reproductor habitual. Para convertir otro artículo, vuelve a ejecutar el comando.

### Archivos de salida

Por ejemplo, **Hola mundo** genera un archivo como `audios/hola_mundo_20261220_183000.mp3`. Si el nombre ya existe, el programa añade `_2`, `_3` y así sucesivamente. Si falla la conversión, elimina el archivo incompleto.

## Pruebas automatizadas

```bash
python -m unittest discover -v
```

Las pruebas utilizan HTML de ejemplo y simulan las peticiones HTTP y el servicio de gTTS. Escriben en carpetas temporales para ejecutarse sin conexión y preservar tus grabaciones.

| Grupo de pruebas | Qué comprueba | Pruebas |
| --- | --- | ---: |
| `TestURL` | Normalización y validación de URL | 5 |
| `TestTexto` | Limpieza y validación del texto | 5 |
| `TestExtraccion` | Selectores CSS y alternativas de extracción | 5 |
| `TestNombre` | Acentos, títulos vacíos y límites de longitud | 3 |
| `TestAudio` | Creación de archivos, nombres repetidos y limpieza | 3 |
| `TestConsola` | Errores HTTP y artículos vacíos | 2 |
| **Total** | | **23** |

### Resultados de las pruebas

![Terminal con las 23 pruebas superadas](screenshots/tests.png)

## Estructura del proyecto

```text
texto_a_voz/
├── screenshots/
│   ├── conversion.png
│   ├── validation.png
│   └── tests.png
├── main.py
├── test_texto_a_voz.py
├── requirements.txt
├── .gitignore
├── README.md
└── README.es.md
```

La lógica de conversión y la interfaz de consola están en `main.py`. La carpeta `audios/` se crea localmente al generar el primer audio y queda excluida de Git.

## Privacidad

El programa solicita la página al sitio de origen y envía el texto extraído a Google mediante gTTS. Utiliza artículos públicos y evita las URL privadas, los enlaces con credenciales y el contenido confidencial.

## Limitaciones

- La interfaz y la voz están en español. El programa no traduce los artículos.
- Las páginas que requieren JavaScript, autenticación o suscripción pueden devolver poco texto o ninguno.
- La búsqueda en todo el documento puede incluir párrafos ajenos al artículo. La limpieza elimina los números entre corchetes aunque formen parte del contenido.
- Los artículos largos pueden tardar varios minutos en procesarse. El servicio de voz puede limitar las solicitudes.

## Objetivos de aprendizaje

- Aplicar selectores CSS al HTML descargado con Python.
- Combinar métodos de cadenas y expresiones regulares para preparar el texto antes de la locución.
- Gestionar por separado los errores HTTP, de síntesis de voz y de escritura.
- Simular dependencias externas en las pruebas y proteger los archivos existentes al guardar.

---

Desarrollado por [Pedro Ignacio Díaz-Alejo](https://github.com/diazalejopedroignacio).
