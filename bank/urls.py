from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AccountViewSet, 
    CardViewSet, 
    TransactionViewSet, 
    DepositViewSet, 
    CreditViewSet
)

router = DefaultRouter()
router.register(r'accounts', AccountViewSet, basename='account')
router.register(r'cards', CardViewSet, basename='card')
router.register(r'transactions', TransactionViewSet, basename='transaction')
router.register(r'deposits', DepositViewSet, basename='deposit')
router.register(r'credits', CreditViewSet, basename='credit')

urlpatterns = [
    path('', include(router.urls)),
]
