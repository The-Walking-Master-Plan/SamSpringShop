from django.urls import path
from . import views
from django.contrib.auth import views as auth_views 

urlpatterns = [
    path('', views.index, name='index'),
    path('detail/<int:pk>/', views.detail, name='detail'),
    path('cart/', views.view_cart, name='view_cart'),
    path('add-to-cart/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('remove-from-cart/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('update-cart/<int:pk>/<str:action>/', views.update_cart, name='update_cart'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='index'), name='logout'),
    path('checkout/', views.checkout, name='checkout'),
    path('notifications/', views.notifications, name='notifications'),
    path('reset_password/', views.password_reset_request, name='reset_password'),
    path('change-password/', views.change_password, name='change_password'),
    path('order-history/', views.order_history, name='order_history'),
    path('profile/', views.profile, name='profile'),
]


