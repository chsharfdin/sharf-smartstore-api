from django.urls import path
from . import views

urlpatterns = [
    path('process/<str:order_number>/', views.ProcessPaymentView.as_view(), name='process_payment'),
]
