"""Convierte el texto de un artículo público en un MP3 en español."""

import re
import unicodedata
from datetime import datetime
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from gtts import gTTS, gTTSError

CARPETA_AUDIOS = Path(__file__).resolve().parent / "audios"
TIMEOUT = 10
TITULO_PREDETERMINADO = "Artículo sin título"
LONGITUD_MAXIMA_TITULO = 100
FORMATO_FECHA = "%Y%m%d_%H%M%S"
USER_AGENT = "ArticleToSpeech/1.0 (https://github.com/diazalejopedroignacio)"


def normalizar_url(url: str) -> str:
    """Quita espacios exteriores y añade HTTPS a dominios sin protocolo."""
    url = url.strip()
    if not url:
        return ""
    if url.startswith("//"):
        return "https:" + url
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url):
        # Un dominio seguido de un puerto también puede contener dos puntos.
        if not re.match(r"^[^/:]+\.[^/:]+:[0-9]+(?:[/?#]|$)", url):
            return url
    return "https://" + url


def validar_url(url: str) -> str | None:
    """Comprueba el formato de la URL normalizada sin acceder a Internet."""
    if not url:
        return "No has introducido ninguna URL."
    if any(c.isspace() or not c.isprintable() for c in url):
        return "La URL contiene espacios o caracteres de control."

    try:
        partes = urlsplit(url)
        if partes.scheme not in ("http", "https"):
            return "El protocolo debe ser HTTP o HTTPS."
        if not partes.hostname or partes.username is not None:
            return "Introduce un dominio sin credenciales."
        if partes.port == 0 or partes.netloc.endswith(":"):
            return "El puerto no es válido."
        dominio = partes.hostname.encode("idna").decode("ascii")
    except ValueError:
        return "Revisa el dominio y el puerto de la URL."

    etiquetas = dominio.split(".")
    if len(etiquetas) < 2 or len(dominio) > 253:
        return "Introduce un dominio válido, por ejemplo, es.wikipedia.org."
    for etiqueta in etiquetas:
        if not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", etiqueta):
            return "El dominio contiene una parte no válida."
    return None


def limpiar_texto(texto: str) -> str:
    """Quita referencias numéricas y corrige espacios sin unir los párrafos."""
    texto = re.sub(r"\[\s*\d+\s*\]", "", texto)
    lineas = []
    for linea in texto.splitlines():
        linea = " ".join(linea.split())
        linea = re.sub(r" +([,.;:!?%)»])", r"\1", linea)
        linea = re.sub(r"([¿¡(«]) +", r"\1", linea)
        if linea:
            lineas.append(linea)
    return "\n".join(lineas)


def extraer_articulo(url: str) -> tuple[str, str]:
    """Descarga una URL validada y devuelve el título y los párrafos limpios."""
    partes = urlsplit(url)
    # urllib necesita una URL ASCII. Conservamos los escapes existentes.
    dominio = partes.netloc.encode("idna").decode("ascii")
    ruta = quote(partes.path, safe="/%:@!$&'()*+,;=-")
    consulta = quote(partes.query, safe="=&%+/?;:@,")
    direccion = urlunsplit((partes.scheme, dominio, ruta, consulta, ""))
    peticion = Request(direccion, headers={"User-Agent": USER_AGENT})
    with urlopen(peticion, timeout=TIMEOUT) as respuesta:
        html = respuesta.read()

    soup = BeautifulSoup(html, "html.parser")
    for elemento in soup.select(
        "sup.reference, sup.mw-ref, script, style, nav, aside, footer"
    ):
        elemento.decompose()

    encabezado = soup.select_one("h1") or soup.select_one("title")
    titulo = encabezado.get_text(" ", strip=True) if encabezado else ""
    titulo = limpiar_texto(titulo) or TITULO_PREDETERMINADO

    for selector in ("article p", "main p", "p"):
        parrafos = soup.select(selector)
        texto = "\n".join(p.get_text(" ", strip=True) for p in parrafos)
        contenido = limpiar_texto(texto)
        if contenido:
            return titulo, contenido
    return titulo, ""


def validar_texto(texto: str) -> str | None:
    """Devuelve None si hay texto con al menos una letra."""
    if not texto.strip():
        return "No se encontró texto en la página."
    if not any(caracter.isalpha() for caracter in texto):
        return "El texto debe contener al menos una letra."
    return None


def generar_nombre_archivo(titulo: str) -> str:
    """Crea un nombre corto a partir del título y de la fecha local."""
    titulo = unicodedata.normalize("NFKD", titulo.lower())
    titulo = titulo.encode("ascii", "ignore").decode("ascii")
    titulo = re.sub(r"[^a-z0-9]+", "_", titulo)
    titulo = titulo[:LONGITUD_MAXIMA_TITULO].strip("_") or "articulo"
    fecha = datetime.now().strftime(FORMATO_FECHA)
    return f"{titulo}_{fecha}.mp3"


def convertir_a_audio(
    texto: str,
    nombre_archivo: str,
    idioma: str = "es",
    lento: bool = False,
) -> Path:
    """Guarda el MP3 sin sobrescribir otro archivo y devuelve su ruta real."""
    CARPETA_AUDIOS.mkdir(parents=True, exist_ok=True)
    audio = gTTS(text=texto, lang=idioma, slow=lento)
    base = CARPETA_AUDIOS / Path(nombre_archivo).name
    destino = base
    numero = 2

    # El modo exclusivo xb falla si el nombre ya existe.
    while True:
        try:
            archivo = destino.open("xb")
            break
        except FileExistsError:
            destino = base.with_name(f"{base.stem}_{numero}{base.suffix}")
            numero += 1

    try:
        with archivo:
            audio.write_to_fp(archivo)
    except (Exception, KeyboardInterrupt):
        # Eliminamos únicamente el MP3 incompleto creado en esta ejecución.
        destino.unlink(missing_ok=True)
        raise
    return destino


def main() -> None:
    """Solicita una URL, descarga el artículo y genera la locución."""
    print("====== CONVERSOR DE ARTÍCULOS A VOZ ======")
    print("El texto del artículo se enviará a Google para generar la voz.")
    url = normalizar_url(input("Introduce la URL del artículo: "))
    error = validar_url(url)
    if error is not None:
        print(error)
        return

    try:
        print("Descargando artículo...")
        titulo, contenido = extraer_articulo(url)
    except HTTPError as e:
        e.close()
        print(f"Error HTTP: {e.code} - {e.reason}")
        return
    except URLError as e:
        print(f"Error de conexión: {e.reason}")
        return
    except TimeoutError:
        print("Se ha agotado el tiempo de espera.")
        return
    except (HTTPException, OSError, ValueError) as e:
        print(f"No se ha podido descargar el artículo: {e}")
        return

    error = validar_texto(contenido)
    if error is not None:
        print(error)
        return

    print(f"Título: {titulo}")
    print(f"Caracteres: {len(contenido)}")
    print(f"Palabras: {len(contenido.split())}")
    nombre = generar_nombre_archivo(titulo)
    try:
        print("Generando audio...")
        ruta = convertir_a_audio(contenido, nombre)
    except gTTSError:
        print("El servicio de síntesis de voz no pudo generar el audio.")
    except OSError as e:
        print(f"No se pudo guardar el audio: {e}")
    except (ValueError, AssertionError, RuntimeError) as e:
        print(f"No se pudo convertir el texto: {e}")
    else:
        print(f"Archivo guardado correctamente en {ruta}")


if __name__ == "__main__":
    main()
