# -*- coding: utf-8 -*-
"""Pruebas del guardado compacto del mapa generado."""

from pathlib import Path
import tempfile
import unittest

import folium

from src.mapa_escuelas.generar_mapa import (
    _compactar_html_generado,
    _guardar_mapa_compacto,
    _inyectar_metadatos_seo,
)


class GenerarMapaTest(unittest.TestCase):
    """Valida la compactacion y escritura del HTML final."""

    def test_compacta_lineas_vacias_e_indentacion(self) -> None:
        """Verifica la transformacion determinista del HTML.

        Precondiciones:
            La muestra contiene lineas vacias y contenido indentado.
        Postcondiciones:
            Confirma que se eliminan espacios iniciales y lineas vacias sin
            alterar el contenido restante.
        """
        html = "<html>\n    <body>\n\n        <p>Mapa</p>\n    </body>\n</html>\n"

        resultado = _compactar_html_generado(html)

        self.assertEqual(
            resultado,
            "<html>\n<body>\n<p>Mapa</p>\n</body>\n</html>\n",
        )

    def test_inyecta_metadatos_seo_y_alternativa_sin_javascript(self) -> None:
        """Verifica el enriquecimiento SEO del documento de Folium.

        Precondiciones:
            La muestra representa la estructura mínima que produce Folium.
        Postcondiciones:
            Confirma que el documento queda identificado en español, con
            metadatos indexables, datos estructurados y un contenido
            alternativo para navegadores sin JavaScript.
        """
        html = "<!DOCTYPE html><html><head></head><body><div id=\"mapa\"></div></body></html>"

        resultado = _inyectar_metadatos_seo(html)

        self.assertIn('<html lang="es-AR">', resultado)
        self.assertIn("<title>Mapa histórico de escuelas primarias", resultado)
        self.assertIn('name="description"', resultado)
        self.assertIn('name="robots"', resultado)
        self.assertIn(
            'rel="canonical" href="https://meolaos.com.ar/mapas/"',
            resultado,
        )
        self.assertIn(
            'property="og:url" content="https://meolaos.com.ar/mapas/"',
            resultado,
        )
        self.assertIn('type="application/ld+json"', resultado)
        self.assertIn('"@type": "Dataset"', resultado)
        self.assertIn("<noscript>", resultado)
        self.assertIn("habilitá JavaScript", resultado)

    def test_guarda_un_mapa_compacto(self) -> None:
        """Verifica la escritura compactada de un mapa Folium real.

        Precondiciones:
            Se puede crear un archivo temporal y Folium puede renderizar un
            mapa basico.
        Postcondiciones:
            Confirma que el archivo existe, conserva el mapa y no contiene
            lineas vacias ni lineas con indentacion inicial.
        """
        mapa = folium.Map(location=[-36.31, -57.67], zoom_start=10)
        with tempfile.TemporaryDirectory() as tmp:
            output_path = Path(tmp) / "mapa.html"

            _guardar_mapa_compacto(mapa, output_path)

            html = output_path.read_text(encoding="utf-8")
            self.assertIn(mapa.get_name(), html)
            self.assertIn('name="description"', html)
            self.assertIn('type="application/ld+json"', html)
            self.assertFalse(any(not linea.strip() for linea in html.splitlines()))
            self.assertFalse(
                any(linea.startswith((" ", "\t")) for linea in html.splitlines())
            )
