from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Offre d'emploi (exemple)
job_offer = {
    "title": "Développeur Python",
    "description": "Nous recherchons un développeur expérimenté en Python, Django, et API REST.",
    "skills": "Python, Django, REST, Git",
    "experience": "3 ans de développement logiciel",
    "education": "Licence en informatique"
}

# Liste de candidats simulée
candidates = [
    {
        "full_name": "Sami El Khattabi",
        "skills": "Python, Flask, Git, HTML",
        "experience": "2 ans de développement Python dans une startup",
        "education": "Licence en génie informatique"
    },
    {
        "full_name": "Nada Benali",
        "skills": "Java, Spring, REST",
        "experience": "5 ans dans des projets backend",
        "education": "Master en systèmes informatiques"
    },
    {
        "full_name": "Youssef Tazi",
        "skills": "Python, Django, REST, Git",
        "experience": "4 ans de développement Python chez une ESN",
        "education": "Licence en informatique"
    }
]

# Fonction de similarité basée sur le texte
def compute_similarity(text1, text2):
    vectorizer = CountVectorizer().fit_transform([text1, text2])
    vectors = vectorizer.toarray()
    return cosine_similarity([vectors[0]], [vectors[1]])[0][0]

# Fonction de score global
def score_candidate(candidate, offer):
    skill_score = compute_similarity(candidate['skills'], offer['skills'])
    exp_score = compute_similarity(candidate['experience'], offer['experience'])
    edu_score = compute_similarity(candidate['education'], offer['education'])

    # Pondération personnalisée
    total_score = (0.4 * skill_score) + (0.35 * exp_score) + (0.25 * edu_score)
    return round(total_score * 100, 2)

# Traitement des candidats
scored_candidates = []
for c in candidates:
    score = score_candidate(c, job_offer)
    scored_candidates.append((c['full_name'], score))

# Tri des résultats
scored_candidates.sort(key=lambda x: x[1], reverse=True)

# Affichage
print("📊 Résultats du matching (du meilleur au moins compatible) :")
for name, score in scored_candidates:
    print(f"- {name} : {score} %")
