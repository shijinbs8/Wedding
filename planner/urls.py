from django.urls import path
from .views import *
from django.contrib.auth import views as auth_views
urlpatterns=[
    path('dashboard/',dashboard,name='dashboard'),
    path('add-expense/', add_expense, name='add_expense'),
    path('expenses/', expense_list, name='expense_list'),
    path('category/<int:pk>/', category_detail, name='category_detail'),
     path('add-vendor/', add_vendor, name='add_vendor'),
    path('vendors/', vendor_list, name='vendor_list'),
    path('vendor/<int:pk>/', vendor_detail, name='vendor_detail'),
    path('vendor/<int:pk>/add-payment/',add_payment, name='add_payment'),
    path('guests/', guest_page, name='guest_page'),
    path('guest/<int:pk>/invite/', toggle_invite, name='toggle_invite'),
     path('', CustomLoginView.as_view(), name='login'),

    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),








]