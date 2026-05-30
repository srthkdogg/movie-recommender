from django.contrib import admin
from django.urls import path, include
from movies import views

urlpatterns = [
    path('', views.home, name='home'),
    path('admin/', admin.site.urls),
    path('movies/', include('movies.urls')),
]
