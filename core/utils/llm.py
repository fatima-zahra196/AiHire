from openai import OpenAI
from django.conf import settings
import json
import re


class OpenAIConfigurationError(RuntimeError):
    """Raised when the CV analysis service is not configured."""


def get_openai_client() -> OpenAI:
    """Create the client only when an analysis is actually requested."""
    if not settings.OPENAI_API_KEY:
        raise OpenAIConfigurationError(
            "La clé OpenAI manque. Définissez OPENAI_API_KEY avant de lancer "
            "l'analyse des CV."
        )
    return OpenAI(api_key=settings.OPENAI_API_KEY)

def recalculate_score(strengths: list, requirements: str) -> int:
    """
    Calcule un score basé uniquement sur les correspondances avec l'offre.
    """
    req_keywords = [kw.strip().lower() for kw in re.split(r"[,\n;/]", requirements) if kw.strip()]
    matched = [skill for skill in strengths if skill.lower() in req_keywords]
    ratio = len(matched) / max(1, len(req_keywords))
    return int(round(5 + ratio * 95))

def evaluate_cv_with_llm(cv_text: str, requirements: str) -> dict:
    system = {
        "role": "system",
        "content": (
            "Tu es un assistant RH strict. Tu évalues un CV selon une offre précise. "
            "Tu renvoies uniquement un objet JSON avec les clés : "
            "score (entre 5 et 100), strengths (liste non vide), gap (liste). "
            "Ne commente rien, ne sors pas du JSON."
        )
    }

    user = {
        "role": "user",
        "content": (
            f"Offre : {requirements}\n\n"
            f"CV : {cv_text}\n\n"
            "Analyse et renvoie uniquement le JSON."
        )
    }

    resp = get_openai_client().chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[system, user],
        temperature=0,
        response_format={"type": "json_object"},
        timeout=60,
    )

    raw = resp.choices[0].message.content.strip()
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        try:
            raw_json = match.group()
            data = json.loads(raw_json)
            # Nettoyage
            if not isinstance(data.get("strengths"), list) or not data["strengths"]:
                data["strengths"] = ["Compétence pertinente"]
            if not isinstance(data.get("gap"), list):
                data["gap"] = []

            # ✅ Recalcul du score uniquement à partir des compétences pertinentes
            data["score"] = recalculate_score(data["strengths"], requirements)

            return data

        except Exception:
            pass

    return {
        "score": 5,
        "strengths": ["Compétence pertinente"],
        "gap": []
    }
