"""
URL configuration for posdb project.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    # ទំព័រដើម / នឹងរត់ទៅកាន់ទំព័រ Login ដោយស្វ័យប្រវត្តិ
    path('', RedirectView.as_view(url='/accounts/login/'), name='home'),
    
    # ផ្ទាំងគ្រប់គ្រង Django admin
    path('admin/', admin.site.urls),
    
    # ភ្ជាប់ទៅកាន់ URL របស់ App sales (/sales/...)
    path('sales/', include('sales.urls')),
    
    # ប្រព័ន្ធ Login, Logout របស់ Django (/accounts/...)
    path('accounts/', include('django.contrib.auth.urls')),
]