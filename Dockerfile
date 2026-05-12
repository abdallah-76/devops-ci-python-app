# ─── Étape 1 : image de base ───────────────────────────────────────────────
# On part d'une image Python légère (slim = moins de poids, plus sécurisée)
FROM python:3.11-slim

# ─── Étape 2 : dossier de travail dans le conteneur ────────────────────────
WORKDIR /app

# ─── Étape 3 : copier et installer les dépendances ─────────────────────────
# On copie d'abord requirements.txt seul → Docker met en cache cette couche
# Si requirements.txt ne change pas, Docker ne réinstalle pas tout à chaque build
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ─── Étape 4 : copier le reste du code ─────────────────────────────────────
COPY . .

# ─── Étape 5 : commande par défaut ─────────────────────────────────────────
# Lance le scanner sur https://example.com par défaut
# On peut surcharger : docker run <image> https://monsite.com
CMD ["python", "-m", "app.scanner", "https://example.com"]
