from django.contrib import admin
from .models import JobOffer
from .models import CandidateApplication

admin.site.register(JobOffer)

admin.site.register(CandidateApplication)