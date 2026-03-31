import sys
sys.path.append(".")
import pytest
from unittest.mock import patch, MagicMock
from extractors.scraper import extraire_livres


# Simule une page HTML minimaliste de books.toscrape.com
HTML_FAKE = """
<html><body>
<article class="product_pod">
  <h3><a title="Book Test">Book Test</a></h3>
  <p class="price_color">£51.77</p>
  <p class="star-rating Three"></p>
  <p class="instock availability">In stock</p>
</article>
</body></html>
"""

def fake_response():
    mock = MagicMock()
    mock.status_code = 200
    mock.text = HTML_FAKE
    return mock


def test_extraire_livres_retourne_liste():
    """Le scraper doit retourner une liste."""
    with patch("extractors.scraper.requests.get", return_value=fake_response()):
        resultat = extraire_livres(nb_pages=1)
    assert isinstance(resultat, list)


def test_extraire_livres_contient_des_livres():
    """Le scraper doit retourner au moins un livre."""
    with patch("extractors.scraper.requests.get", return_value=fake_response()):
        resultat = extraire_livres(nb_pages=1)
    assert len(resultat) > 0


def test_extraire_livres_champs_presents():
    """Chaque livre doit avoir les bons champs."""
    with patch("extractors.scraper.requests.get", return_value=fake_response()):
        resultat = extraire_livres(nb_pages=1)
    livre = resultat[0]
    assert "titre" in livre
    assert "prix" in livre
    assert "note" in livre
    assert "disponibilite" in livre
    assert "extrait_le" in livre


def test_extraire_livres_erreur_http():
    """Le scraper doit retourner liste vide si erreur HTTP."""
    mock = MagicMock()
    mock.status_code = 404
    with patch("extractors.scraper.requests.get", return_value=mock):
        resultat = extraire_livres(nb_pages=1)
    assert resultat == []