# AiHire2

Application Django de présélection de CV avec une analyse OpenAI en seconde phase.

## Installation sous PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:OPENAI_API_KEY = "votre-nouvelle-cle"
$env:DJANGO_SECRET_KEY = "une-longue-valeur-aleatoire"
python manage.py migrate
python manage.py runserver
```

La variable `OPENAI_MODEL` est facultative et vaut `gpt-4o-mini` par défaut :

```powershell
$env:OPENAI_MODEL = "gpt-4o-mini"
```

Les variables définies avec `$env:` ne durent que pendant la session PowerShell
actuelle. Ne placez jamais une vraie clé dans `settings.py`, `.env.example` ou Git.
