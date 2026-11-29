# -*- coding: utf-8 -*-
"""Genera el mapa interactivo de escuelas primarias de Dolores."""

import logging
from pathlib import Path

import folium

from .config import OUTPUT_PATH
from .datos import (
    cargar_escuelas_por_padron_csv,
    cargar_limite_dolores,
)
from .mapa import crear_mapa


SEO_TITLE = "Mapa histórico de escuelas primarias de Dolores | 2010–2026"
SEO_DESCRIPTION = (
    "Mapa interactivo de las escuelas primarias rurales y urbanas del partido "
    "de Dolores, provincia de Buenos Aires, según padrones de 2010 a 2026."
)
SEO_CANONICAL_URL = "https://meolaos.com.ar/mapas/"
SEO_SITEMAP_URL = f"{SEO_CANONICAL_URL}sitemap.xml"


def _inyectar_metadatos_seo(html: str) -> str:
    """Incorpora metadatos y alternativa sin JavaScript al HTML del mapa.

    Precondiciones:
        ``html`` es un documento HTML completo generado por Folium y contiene
        las etiquetas ``<html>``, ``<head>`` y ``<body>`` una vez cada una.
    Postcondiciones:
        Retorna un documento nuevo en español de Argentina, con título,
        descripción, directivas de indexación, datos estructurados y una
        alternativa accesible cuando JavaScript no está disponible; no modifica
        la cadena recibida.
    """
    etiquetas_requeridas = ("<html>", "<head>", "<body>")
    if any(html.count(etiqueta) != 1 for etiqueta in etiquetas_requeridas):
        raise ValueError("El HTML de Folium no tiene la estructura esperada.")

    metadatos = f"""
<title>{SEO_TITLE}</title>
<meta name="description" content="{SEO_DESCRIPTION}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="author" content="Verónica Meo Laos">
<meta name="theme-color" content="#212529">
<link rel="canonical" href="{SEO_CANONICAL_URL}">
<link rel="sitemap" type="application/xml" title="Sitemap" href="{SEO_SITEMAP_URL}">
<meta property="og:locale" content="es_AR">
<meta property="og:type" content="website">
<meta property="og:url" content="{SEO_CANONICAL_URL}">
<meta property="og:title" content="{SEO_TITLE}">
<meta property="og:description" content="{SEO_DESCRIPTION}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{SEO_TITLE}">
<meta name="twitter:description" content="{SEO_DESCRIPTION}">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Dataset",
  "name": "Mapa histórico de escuelas primarias de Dolores",
  "description": "{SEO_DESCRIPTION}",
  "inLanguage": "es-AR",
  "temporalCoverage": "2010/2026",
  "spatialCoverage": {{
    "@type": "Place",
    "name": "Partido de Dolores, provincia de Buenos Aires, Argentina"
  }},
  "creator": {{
    "@type": "Person",
    "name": "Verónica Meo Laos"
  }},
  "sameAs": "https://voces-rurales-dolores.blogspot.com/"
}}
</script>
""".strip()
    alternativa = f"""
<noscript>
<main>
<h1>{SEO_TITLE}</h1>
<p>{SEO_DESCRIPTION}</p>
<p>Para explorar los marcadores y los padrones, habilitá JavaScript en el navegador.</p>
</main>
</noscript>
""".strip()

    documento_con_seo = html.replace("<html>", '<html lang="es-AR">', 1)
    documento_con_seo = documento_con_seo.replace(
        "<head>",
        f"<head>\n{metadatos}",
        1,
    )
    return documento_con_seo.replace("<body>", f"<body>\n{alternativa}", 1)


def _compactar_html_generado(html: str) -> str:
    """Elimina lineas vacias e indentacion del HTML generado por Folium.

    Precondiciones:
        ``html`` contiene un documento generado por Folium donde la sangria al
        comienzo de cada linea no representa contenido visual significativo.
    Postcondiciones:
        Retorna una nueva cadena sin lineas vacias ni espacios iniciales, con
        un unico salto de linea final; no modifica la cadena recibida.
    """
    lineas_compactas = (
        linea.lstrip()
        for linea in html.splitlines()
        if linea.strip()
    )
    return "\n".join(lineas_compactas) + "\n"


def _guardar_mapa_compacto(mapa: folium.Map, output_path: Path) -> None:
    """Guarda un mapa Folium y compacta el HTML resultante.

    Precondiciones:
        ``mapa`` puede serializarse como HTML y el directorio padre de
        ``output_path`` existe y permite escritura.
    Postcondiciones:
        Escribe en ``output_path`` el mapa completo sin lineas vacias ni
        indentacion inicial innecesaria y retorna ``None``.
    """
    mapa.save(output_path)
    html = _inyectar_metadatos_seo(output_path.read_text(encoding="utf-8"))
    output_path.write_text(_compactar_html_generado(html), encoding="utf-8")


def main() -> None:
    """Genera y guarda el mapa interactivo usando las fuentes configuradas.

    Precondiciones:
        Las rutas configuradas contienen el limite y los CSV compatibles con
        sus respectivas funciones de carga, y ``OUTPUT_PATH`` es escribible.
    Postcondiciones:
        Guarda el mapa compactado en ``OUTPUT_PATH``, informa la ruta por
        salida estandar y retorna ``None``.
    """
    logging.basicConfig(format="%(levelname)s: %(message)s", level=logging.INFO)
    limite_dolores = cargar_limite_dolores()
    escuelas_por_padron = cargar_escuelas_por_padron_csv()
    mapa = crear_mapa(escuelas_por_padron, limite_dolores)
    _guardar_mapa_compacto(mapa, OUTPUT_PATH)
    print(f"Mapa generado: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
