from django.urls import path
from . import views
from .views import post_job_offer
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LoginView
from .views import matched_candidates
from .views import matched_candidates_from_cv
from .views import configure_match_settings
from .views import submit_application
from .views import job_detail
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('apply/<int:job_id>/', views.submit_application, name='submit_application'),

    path('jobs/', views.job_list, name='job_list'),
    path('post-offer/', views.post_job_offer, name='post_job_offer'),
    path('my-offers/', views.my_offers, name='my_offers'),
    path('delete-offer/<int:offer_id>/', views.delete_offer, name='delete_offer'),
    path('thank-u/', views.thank_you, name='thank_you'),
    path('offers/<int:offer_id>/edit/', views.edit_offer, name='edit_offer'),
    path('login1/', LoginView.as_view(template_name='core/login.html'), name='login1'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login1'), name='logout'),
    path('offers/<int:offer_id>/applicants/', views.offer_applicants, name='offer_applicants'),
    path('offers/<int:offer_id>/matched/', matched_candidates, name='matched_candidates'),
    path('applicant/<int:applicant_id>/', views.view_applicant_profile, name='applicant_profile'),
    path('offers/<int:offer_id>/matched-cv/', matched_candidates_from_cv, name='matched_candidates_cv'),
    path('dashboard/offer/<int:offer_id>/settings/',configure_match_settings,name='configure_match_settings'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
    
    


]
