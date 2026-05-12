"""
scanner.py — Mini scanner de sécurité web
Vérifie les en-têtes HTTP de sécurité d'une URL donnée.
"""

import requests

# Liste des en-têtes de sécurité recommandés (OWASP)
SECURITY_HEADERS = [
    "Strict-Transport-Security",   # Force HTTPS
    "X-Content-Type-Options",      # Empêche le MIME sniffing
    "X-Frame-Options",             # Protège contre le clickjacking
    "Content-Security-Policy",     # Contrôle les ressources chargées
    "X-XSS-Protection",            # Protection XSS (ancien)
    "Referrer-Policy",             # Contrôle les infos de référence
]


def scan_headers(url: str) -> dict:
    """
    Envoie une requête HTTP GET à l'URL et analyse les en-têtes de sécurité.

    Args:
        url: L'URL à analyser (ex: https://example.com)

    Returns:
        dict avec 'present' et 'missing' headers
    """
    try:
        response = requests.get(url, timeout=10)
        headers = response.headers

        present = []
        missing = []

        for header in SECURITY_HEADERS:
            if header in headers:
                present.append(header)
            else:
                missing.append(header)

        return {
            "url": url,
            "status_code": response.status_code,
            "present": present,
            "missing": missing,
            "score": len(present),
            "total": len(SECURITY_HEADERS),
        }

    except requests.exceptions.RequestException as e:
        return {"url": url, "error": str(e)}


def print_report(result: dict):
    """Affiche un rapport lisible dans le terminal."""
    if "error" in result:
        print(f"❌ Erreur : {result['error']}")
        return

    print(f"\n🔍 Analyse de : {result['url']}")
    print(f"📡 Status HTTP : {result['status_code']}")
    print(f"✅ Score : {result['score']} / {result['total']} en-têtes présents\n")

    print("✅ En-têtes présents :")
    for h in result["present"]:
        print(f"   ✔ {h}")

    print("\n⚠️  En-têtes manquants :")
    for h in result["missing"]:
        print(f"   ✘ {h}")


if __name__ == "__main__":
    import sys
    url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    result = scan_headers(url)
    print_report(result)
