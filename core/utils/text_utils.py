import re

def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)   # supprime ponctuation
    text = re.sub(r'\s+', ' ', text)       # écrase les espaces multiples
    return text.strip()

def extract_keywords(text: str) -> set:
    """
    Extrait un set de mots (longueur ≥ 3) depuis le texte nettoyé.
    """
    words = clean_text(text).split()
    return {w for w in words if len(w) >= 3}

def keyword_similarity(cand_text: str, offer_text: str) -> float:
    """
    Renvoie un score entre 0.0 et 1.0 = 
    (# mots clés candidats ∩ mots clés offre) / (# mots clés offre)
    """
    offer_kws = extract_keywords(offer_text)
    if not offer_kws:
        return 0.0
    cand_kws = extract_keywords(cand_text)
    matched = cand_kws & offer_kws
    return len(matched) / len(offer_kws)
