import fitz  # PyMuPDF
import os
from django.conf import settings

def extract_text_from_pdf(src):
    """
    Si src est un str on l’interprète comme un chemin.
    Sinon on l’interprète comme un InMemoryUploadedFile/Django FieldFile
    """
    # 1) Déterminer le chemin à ouvrir
    if isinstance(src, str):
        # On reçoit directement un chemin sur disque
        path = src
    else:
        # C’est un fichier uploadé : on l’enregistre temporairement
        temp_dir = os.path.join(settings.BASE_DIR, 'tmp')
        os.makedirs(temp_dir, exist_ok=True)

        # On ne garde QUE le nom de base, pas le dossier (ex: "cv_xxx.pdf")
        filename = os.path.basename(src.name)
        path = os.path.join(temp_dir, filename)

        # Écriture du fichier
        with open(path, 'wb') as f:
            for chunk in src.chunks():
                f.write(chunk)

    # 2) Extraction du texte
    text = ""
    with fitz.open(path) as doc:
        for page in doc:
            text += page.get_text()

    # 3) Nettoyage si c’était un upload
    if not isinstance(src, str):
        try:
            os.remove(path)
        except OSError:
            pass

    return text
