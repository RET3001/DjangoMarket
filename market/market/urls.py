from django.urls import path, include
from main.admin import custom_admin_site
from main import views

urlpatterns = [
    path('admin/', custom_admin_site.urls),
    path('', views.main),
    path('registration/', views.registration),
    path('login/', views.user_login),
    path('logout/', views.user_logout),
    path('cart/', views.cart),
    path('delete_from_cart/', views.delete_from_cart),
    path('pay/', views.pay),
    path('rate_product/', views.rate_product),
]
