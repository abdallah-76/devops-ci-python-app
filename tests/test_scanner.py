"""
test_scanner.py — Tests unitaires pour scanner.py
On utilise pytest + unittest.mock pour simuler les requêtes HTTP
sans avoir besoin d'internet pendant les tests CI.
"""

import pytest
from unittest.mock import patch, MagicMock
from app.scanner import scan_headers, SECURITY_HEADERS


def make_mock_response(headers: dict, status_code: int = 200):
    """Crée une fausse réponse HTTP pour les tests."""
    mock = MagicMock()
    mock.status_code = status_code
    mock.headers = headers
    return mock


class TestScanHeaders:

    def test_all_headers_present(self):
        """Si tous les en-têtes sont présents, le score doit être maximal."""
        fake_headers = {h: "value" for h in SECURITY_HEADERS}

        with patch("app.scanner.requests.get", return_value=make_mock_response(fake_headers)):
            result = scan_headers("https://example.com")

        assert result["score"] == len(SECURITY_HEADERS)
        assert result["missing"] == []
        assert len(result["present"]) == len(SECURITY_HEADERS)

    def test_no_headers_present(self):
        """Si aucun en-tête n'est présent, le score doit être 0."""
        with patch("app.scanner.requests.get", return_value=make_mock_response({})):
            result = scan_headers("https://example.com")

        assert result["score"] == 0
        assert result["present"] == []
        assert len(result["missing"]) == len(SECURITY_HEADERS)

    def test_partial_headers(self):
        """Teste avec seulement 2 en-têtes présents."""
        fake_headers = {
            "Strict-Transport-Security": "max-age=31536000",
            "X-Frame-Options": "DENY",
        }

        with patch("app.scanner.requests.get", return_value=make_mock_response(fake_headers)):
            result = scan_headers("https://example.com")

        assert result["score"] == 2
        assert "Strict-Transport-Security" in result["present"]
        assert "X-Frame-Options" in result["present"]
        assert "Content-Security-Policy" in result["missing"]

    def test_http_error(self):
        """Si la requête échoue, on doit avoir une clé 'error'."""
        import requests as req

        with patch("app.scanner.requests.get", side_effect=req.exceptions.ConnectionError("unreachable")):
            result = scan_headers("https://invalid-url.xyz")

        assert "error" in result
        assert "url" in result

    def test_status_code_returned(self):
        """Vérifie que le status code HTTP est bien retourné."""
        with patch("app.scanner.requests.get", return_value=make_mock_response({}, status_code=404)):
            result = scan_headers("https://example.com/notfound")

        assert result["status_code"] == 404
