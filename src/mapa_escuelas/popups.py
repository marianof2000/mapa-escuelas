# -*- coding: utf-8 -*-
"""Construcción del contenido de las fichas de las escuelas."""
from html import escape
from pathlib import Path
import branca
import folium
from .config import (
    IMAGENES_POPUP_PATH, IMAGEN_EXTENSION, IMAGEN_MUESTRA,
    IMAGEN_WEB_PATH, SPOTIFY_URL,
)
from .datos import _normalizar_cueanexo
from .plantillas import cargar_plantilla


def _agregar_estilos_popups(mapa: folium.Map) -> None:
    """Agrega una sola vez al mapa los estilos compartidos por los popups.

    Precondiciones:
        ``mapa`` posee un elemento raiz y la plantilla ``popups.css`` esta
        disponible dentro del paquete.
    Postcondiciones:
        Agrega una etiqueta ``style`` al encabezado de ``mapa`` durante esta
        invocacion y retorna ``None``.
    """
    css = cargar_plantilla("popups.css")
    mapa.get_root().header.add_child(folium.Element(f"<style>\n{css}\n</style>"))

def _separar_nombre(nombre_completo: str) -> tuple[str, str]:
    """Separa la denominacion de escuela de su nombre propio entre comillas.

    Precondiciones:
        ``nombre_completo`` es una cadena.
    Postcondiciones:
        Retorna una tupla de dos cadenas; la primera queda en formato titulo y
        la segunda es vacia o comienza en la primera comilla del texto original.
    """
    if '"' not in nombre_completo:
        return nombre_completo.title(), ""

    indice = nombre_completo.index('"')
    escuela = nombre_completo[:indice].strip().title()
    nombre = nombre_completo[indice:].strip()
    return escuela, nombre

def _ruta_imagen_popup(cueanexo: object) -> Path:
    """Construye la ruta local de la imagen asociada a una escuela.

    Precondiciones:
        ``cueanexo`` puede convertirse a texto.
    Postcondiciones:
        Retorna una ruta dentro de ``IMAGENES_POPUP_PATH`` con la extension
        configurada; no crea ni modifica el archivo.
    """
    cueanexo_limpio = _normalizar_cueanexo(cueanexo)
    return IMAGENES_POPUP_PATH / f"{cueanexo_limpio}{IMAGEN_EXTENSION}"

def _imagen_popup_src(cueanexo: object, usar_generica: bool = False) -> str:
    """Obtiene la URL relativa de una imagen de popup existente.

    Precondiciones:
        ``cueanexo`` cumple el contrato de :func:`_ruta_imagen_popup` y
        ``usar_generica`` es un booleano.
    Postcondiciones:
        Retorna la miniatura generica cuando se solicita; en caso contrario,
        retorna la imagen propia si existe o la miniatura como respaldo.
    """
    if not usar_generica:
        ruta = _ruta_imagen_popup(cueanexo)
        if ruta.exists():
            return f"{IMAGEN_WEB_PATH}/{ruta.name}"

    ruta_muestra = IMAGENES_POPUP_PATH / IMAGEN_MUESTRA
    if not ruta_muestra.exists():
        return ""
    return f"{IMAGEN_WEB_PATH}/{ruta_muestra.name}"


def _url_spotify_embed(url: str) -> str:
    """Convierte la URL pública de un episodio en su versión embebible.

    Precondiciones:
        ``url`` es una URL de Spotify o una cadena vacía.
    Postcondiciones:
        Retorna una URL que puede usarse en un ``iframe``; conserva las URLs
        ya embebibles y usa ``SPOTIFY_URL`` cuando no se recibe una URL.
    """
    url_limpia = url.strip() or SPOTIFY_URL
    return url_limpia.replace(
        "https://open.spotify.com/episode/",
        "https://open.spotify.com/embed/episode/",
        1,
    )

def _crear_popup_html(
    nombre_completo: str,
    domicilio: str,
    ambito: str,
    cueanexo: object,
    link: str = "",
    historia: str = "Historia no disponible.",
    spotify_url: str = "",
) -> str:
    """Genera el HTML seguro del popup de una escuela.

    Precondiciones:
        ``nombre_completo``, ``domicilio`` y ``ambito`` son representables
        como texto, y ``cueanexo`` identifica la escuela.
    Postcondiciones:
        Retorna una cadena HTML con los datos escapados, el reproductor y, si
        existe, la imagen de la escuela. Para el ámbito urbano usa la imagen
        genérica y omite la historia y el reproductor; no modifica sus
        argumentos.
    """
    escuela, nombre = _separar_nombre(str(nombre_completo))
    es_urbana = str(ambito).strip().casefold() == "urbano"
    reproductor_html = ""
    if not es_urbana:
        reproductor_url = _url_spotify_embed(spotify_url)
        reproductor_html = f"""
            <p>
                <iframe style="border-radius:12px"
                src="{escape(reproductor_url)}"
                width="100%" height="100" frameBorder="0"
                allowfullscreen="" allow="autoplay;
                clipboard-write; encrypted-media; fullscreen;
                picture-in-picture" loading="lazy">
                </iframe>
            </p>
        """
    imagen_src = _imagen_popup_src(cueanexo, usar_generica=es_urbana)
    imagen_alt = f"Imagen ilustrativa de {escuela}"
    historia_html = ""
    if not es_urbana:
        historia_html = f"""
            <div class="popup-historia">
                <strong>Historia:</strong>
                <p>{escape(historia).replace("\n", "<br>")}</p>
            </div>
        """
    link_html = ""
    if link:
        link_html = f"""
            <p class="popup-link">
                <a href="{escape(link)}" target="_blank" rel="noopener noreferrer">
                    Abrir enlace de la escuela
                </a>
            </p>
        """
    imagen_html = ""
    if imagen_src:
        imagen_html = f"""
        <figure class="popup-imagen">
            <img
                src="{escape(imagen_src)}"
                alt="{escape(imagen_alt)}"
                loading="lazy"
            >
        </figure>
        """
    return f"""
        <div class="popup-contenido">
            <h4>
                {escape(escuela)} <br>
                {escape(nombre)}
            </h4>
            <p>
                <strong>Ubicación:</strong> {escape(str(domicilio))} <br>
                <strong>Ambito:</strong> {escape(str(ambito))} <br>
            </p>
            {reproductor_html}
            {historia_html}
            {link_html}
            {imagen_html}
        </div>
    """

def _crear_popup_desde_html(html: str) -> folium.Popup:
    """Construye un popup Folium a partir de contenido HTML.

    Precondiciones:
        ``html`` es una cadena con contenido apto para insertar en el mapa.
    Postcondiciones:
        Retorna un nuevo ``folium.Popup`` con ancho maximo de 600 pixeles; no
        modifica la cadena recibida.
    """
    return folium.Popup(branca.element.Html(html, script=True), max_width=600)
