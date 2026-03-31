import sys
sys.path.append(".")
import pytest
from unittest.mock import patch, MagicMock
from loaders.minio_loader import charger_dans_minio, creer_bucket_si_absent


def test_charger_dans_minio_succes():
    """Le loader doit retourner True si tout va bien."""
    donnees = [{"titre": "Book One", "prix": 51.77}]
    with patch("loaders.minio_loader.Minio") as mock_minio:
        mock_client = MagicMock()
        mock_client.bucket_exists.return_value = True
        mock_minio.return_value = mock_client
        resultat = charger_dans_minio(donnees, "raw", "test.csv")
    assert resultat == True


def test_charger_dans_minio_echec():
    """Le loader doit retourner False si erreur MinIO."""
    donnees = [{"titre": "Book One", "prix": 51.77}]
    with patch("loaders.minio_loader.Minio") as mock_minio:
        mock_minio.side_effect = Exception("Erreur connexion")
        resultat = charger_dans_minio(donnees, "raw", "test.csv")
    assert resultat == False


def test_charger_liste_vide():
    """Le loader doit gerer une liste vide."""
    with patch("loaders.minio_loader.Minio") as mock_minio:
        mock_client = MagicMock()
        mock_client.bucket_exists.return_value = True
        mock_minio.return_value = mock_client
        resultat = charger_dans_minio([], "raw", "vide.csv")
    assert resultat == True


