"""Manual smoke test for the OpenAI CV analysis (not run by Django tests)."""

import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django

django.setup()

from core.utils.llm import evaluate_cv_with_llm


if __name__ == '__main__':
    cv_text = (
        "Salma Alaoui a travaillé dans le marketing. "
        "Aucune compétence technique n'est mentionnée."
    )
    requirements = (
        "Nous cherchons un développeur Fullstack maîtrisant Python, Django "
        "et les API REST."
    )
    print(evaluate_cv_with_llm(cv_text, requirements))
