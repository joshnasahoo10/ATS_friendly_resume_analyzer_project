from django.urls import path
from .views import home, login_page, upload_resume, register_page

urlpatterns = [
    path('', home, name='home'),
    path('login/', login_page, name='login'),
    path('register/', register_page, name='register'),  
    path('upload/', upload_resume, name='upload'),
]