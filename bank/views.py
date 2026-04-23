from rest_framework import viewsets, permissions
from django.db.models import Q  # Обязательно для истории
from .models import Accounts, Cards, Transaction, Deposit, Credit
from .serializers import (
    AccountSerializer, CardSerializer, TransactionSerializer, 
    DepositSerializer, CreditSerializer
)
from .permissions import IsAdminOrReadOnly, IsAccountOwner, IsTransactionParticipant

class AccountViewSet(viewsets.ModelViewSet):
    serializer_class = AccountSerializer
    permission_classes = [IsAccountOwner] 

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Accounts.objects.none()
            
        if getattr(self.request.user, 'role', None) == 'ADMIN':
            return Accounts.objects.all()
        return Accounts.objects.filter(user=self.request.user)

class CardViewSet(viewsets.ModelViewSet):
    serializer_class = CardSerializer
    permission_classes = [IsAccountOwner]

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Cards.objects.none()
        return Cards.objects.filter(account__user=self.request.user)

class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated, IsTransactionParticipant]

    def get_queryset(self):
        if not hasattr(self.request.user, 'account'):
            return Transaction.objects.none()
        user_acc = self.request.user.account
        return Transaction.objects.filter(
            Q(sender=user_acc) | Q(receiver=user_acc)
        ).order_by('-created_at')

class DepositViewSet(viewsets.ModelViewSet):
    serializer_class = DepositSerializer
    permission_classes = [IsAccountOwner]

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Deposit.objects.none()
        return Deposit.objects.filter(card__account__user=self.request.user)

class CreditViewSet(viewsets.ModelViewSet):
    serializer_class = CreditSerializer
    permission_classes = [IsAccountOwner]

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Credit.objects.none()
        return Credit.objects.filter(card__account__user=self.request.user)
