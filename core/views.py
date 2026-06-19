from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .forms import CandidateApplicationForm
from django.shortcuts import render
from .models import JobOffer
from .forms import PostJobOfferForm
from django.http import HttpResponseForbidden
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .models import CandidateApplication
from django.http import HttpResponse
from .utils.cv_parser import extract_text_from_pdf
from sklearn.feature_extraction.text import CountVectorizer
from .forms import OfferMatchSettingsForm
import re
from .utils.text_utils import extract_keywords, keyword_similarity
from .utils.llm import OpenAIConfigurationError, evaluate_cv_with_llm
from .models import  CVAnalysis





from django.http import HttpResponseBadRequest

# core/views.py
from django.shortcuts import render, get_object_or_404

def submit_application(request, job_id):
    job = get_object_or_404(JobOffer, id=job_id)

    if request.method == 'POST':
        form = CandidateApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.save()
            return render(request, 'core/thank_you.html')
    else:
        form = CandidateApplicationForm()

    return render(request, 'core/apply.html', {
        'form': form,
        'job': job,
    })




def job_list(request):
    jobs = JobOffer.objects.all().order_by('-posted_at')  # Les plus récentes d'abord
    return render(request, 'core/job_list.html', {'jobs': jobs})
    qs = Job.objects.all()
    if q:
        qs = qs.filter(
        Q(title__icontains=q) |
        Q(location__icontains=q) |
        Q(description__icontains=q)
        )




@login_required
def post_job_offer(request):
    if request.method == 'POST':
        form = PostJobOfferForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.created_by = request.user  # Le RH connecté
            job.save()
            return redirect('job_list')  # Rediriger vers la liste des offres (ou autre page)
    else:
        form = PostJobOfferForm()
    
    return render(request, 'core/post_offer.html', {'form': form})

@login_required
def my_offers(request):
    offers = JobOffer.objects.filter(created_by=request.user).order_by('-posted_at')
    return render(request, 'core/my_offers.html', {'offers': offers})   

@login_required
def delete_offer(request, offer_id):
    offer = get_object_or_404(JobOffer, id=offer_id)

    # ✅ Vérifie que l'utilisateur est bien le créateur
    if offer.created_by != request.user:
        return HttpResponseForbidden("Vous n'avez pas le droit de supprimer cette offre.")

    if request.method == 'POST':
        offer.delete()
        return redirect('my_offers')

    # 👇 Optionnel : redirige si quelqu’un accède sans POST
    return redirect('my_offers')

def thank_you(request):
    return render(request, 'core/thank_you.html')

@login_required
def edit_offer(request, offer_id):
    offer = get_object_or_404(JobOffer, id=offer_id)

    # ✅ Sécurité : seul le créateur peut modifier
    if offer.created_by != request.user:
        return HttpResponseForbidden("Vous ne pouvez pas modifier cette offre.")

    if request.method == 'POST':
        form = PostJobOfferForm(request.POST, instance=offer)
        if form.is_valid():
            form.save()
            return redirect('my_offers')
    else:
        form = PostJobOfferForm(instance=offer)

    return render(request, 'core/edit_offer.html', {'form': form, 'offer': offer})



def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)   # remplace ponctuation par espaces
    text = re.sub(r'\s+', ' ', text)       # écrase les espaces multiples
    return text.strip()

def extract_keywords(text):
    """
    Nettoyage + split sur espace
    Garde les mots de longueur ≥ 3
    """
    words = clean_text(text).split()
    return {w for w in words if len(w) >= 3}





def offer_applicants(request, offer_id):
    offer = get_object_or_404(JobOffer, id=offer_id)
    applicants = CandidateApplication.objects.filter(job=offer)

    return render(request, 'core/offer_applicants.html', {
        'offer': offer,
        'applicants': applicants
    })

def view_applicant_profile(request, applicant_id):
    candidate = get_object_or_404(CandidateApplication, id=applicant_id)
    return render(request, 'core/applicant_profile.html', {'candidate': candidate})



def run_phase1(offer, settings):
    """
    Retourne la liste triée de dicts {'candidate': c, 'score': X}
    selon le filtrage mots-clés *pondéré*, puis seuil+top_k.
    """
    prio = settings.get('priority_keywords', {})      # ex: {'python':2,'git':1,'sql':0.5}
    total_weight = sum(prio.values()) or 1.0

    results = []
    for c in CandidateApplication.objects.filter(job=offer):
        text = (c.skills + ' ' + c.experience + ' ' + c.education).lower()
        # calcule score mots-clés
        match_score = 0.0
        for kw, w in prio.items():
            if kw in text:
                match_score += w
        normalized = match_score / total_weight
        results.append({'candidate': c, 'score': round(normalized * 100, 2)})

    sorted_results = sorted(results, key=lambda x: x['score'], reverse=True)

    # Applique seuil et top_k issus de settings
    thr = settings.get('threshold', 0.5) * 100      # converti en %
    k   = settings.get('phase1_limit', len(sorted_results))
    phase1 = [r for r in sorted_results if r['score'] >= thr]
    if len(phase1) < k:
        rem = [r for r in sorted_results if r['score'] < thr]
        phase1 += rem[: k - len(phase1)]
    return phase1



@login_required
def matched_candidates(request, offer_id):
    offer    = get_object_or_404(JobOffer, id=offer_id)
    settings = request.session.get(f'match_settings_{offer_id}', {})
    phase1   = run_phase1(offer, settings)
    return render(request, 'core/matched_candidates.html', {
        'offer': offer,
        'results': phase1
    })


def compute_similarity(candidate_text, offer_requirements):
    """
    Renvoie un score [0.0–1.0] = 
    (# mots clés candidats ∩ mots clés offre) / (# mots clés offre)
    """
    offer_kws = extract_keywords(offer_requirements)
    if not offer_kws:
        return 0.0

    cand_kws = extract_keywords(candidate_text)
    matched = cand_kws & offer_kws
    return len(matched) / len(offer_kws)




@login_required
def matched_candidates_from_cv(request, offer_id):
    """
    Phase 2 : pour chaque candidat présélectionné (phase 1),
    on récupère ou on calcule son analyse LLM puis on renvoie
    le tableau trié par score.
    """
    offer = get_object_or_404(JobOffer, id=offer_id)
    settings = request.session.get(f'match_settings_{offer_id}', {})
    phase1 = run_phase1(offer, settings)

    results = []
    for item in phase1:
        candidate = item['candidate']

        # 1) Essaie de récupérer l'analyse déjà enregistrée
        try:
            analysis = candidate.analysis
        except CVAnalysis.DoesNotExist:
            # 2) Analyse absente en base, on la génère
            resume_path = candidate.resume.path
            text = extract_text_from_pdf(resume_path)

            # Appel LLM pour évaluation
            try:
                llm_data = evaluate_cv_with_llm(text, offer.requirements)
            except OpenAIConfigurationError as exc:
                return HttpResponse(str(exc), status=503, content_type='text/plain; charset=utf-8')

            # Sauvegarde en base
            analysis = CVAnalysis.objects.create(
                application=candidate,
                score=llm_data['score'],
                strengths=llm_data.get('strengths', []),
                gap=llm_data.get('gap', [])
            )

        # 3) On construit une ligne résultat
        results.append({
            'candidate': candidate,
            'score': analysis.score,
            'strengths': analysis.strengths,
            'gap': analysis.gap,
        })

    # 4) Tri + limite des résultats
    results = sorted(results, key=lambda r: r['score'], reverse=True)
    phase2_limit = settings.get('phase2_limit', len(results))
    final_results = results[:phase2_limit]

    return render(request, 'core/matched_candidates_cv.html', {
        'offer': offer,
        'results': final_results,
    })
    

@login_required
def configure_match_settings(request, offer_id):
    offer = get_object_or_404(JobOffer, id=offer_id)

    if request.method == 'POST':
        # récupération du POST
        threshold      = float(request.POST['threshold'])
        phase1_limit   = int(request.POST['phase1_limit'])
        phase2_limit   = int(request.POST['phase2_limit'])
        exp_threshold  = request.POST.get('exp_threshold', offer.min_experience_years)

        # Récupère chaque ligne de mots-clés + poids
        kws     = request.POST.getlist('kw')
        wts     = request.POST.getlist('weight')
        priority = {}
        for kw, wt in zip(kws, wts):
            kw = kw.strip().lower()
            if not kw:
                continue
            try:
                priority[kw] = float(wt)
            except ValueError:
                priority[kw] = 1.0

        # Enregistre en session
        request.session[f'match_settings_{offer_id}'] = {
            'threshold':        threshold,
            'phase1_limit':     phase1_limit,
            'phase2_limit':     phase2_limit,
            'exp_threshold':    exp_threshold,
            'priority_keywords': priority,
        }

        return redirect('matched_candidates', offer_id=offer_id)

    # GET : récupère ce qu'il y a en session (ou valeurs par défaut)
    settings = request.session.get(f'match_settings_{offer_id}', {})
    settings.setdefault('priority_keywords', {})
    settings.setdefault('exp_threshold', offer.min_experience_years)

    return render(request, 'core/configure_match.html', {
        'offer':   offer,
        'settings': settings,
    })

def job_detail(request, job_id):
    job = get_object_or_404(JobOffer, id=job_id)
    return render(request, 'core/job_detail.html', {'job': job})
