from django.db import models
from django.contrib.auth.models import AbstractUser
from accounts.models import Users

class Accounts(models.Model):
    user = models.OneToOneField(Users, on_delete=models.CASCADE, related_name='account')
    first_name = models.CharField(max_length=250, blank=True, null=True)
    last_name = models.CharField(max_length=250, blank=True, null=True)
    passport_id = models.BigIntegerField(unique=True)
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Account: {self.user.username or self.user.phone_number}"

class Cards(models.Model):
    account = models.ForeignKey(Accounts, on_delete=models.CASCADE, related_name='cards')
    card_token = models.BigIntegerField(unique=True)
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)
    pin = models.IntegerField()

class Transaction(models.Model):
    sender = models.ForeignKey(Accounts, on_delete=models.CASCADE, related_name='sent_transactions')
    receiver = models.ForeignKey(Accounts, on_delete=models.CASCADE, related_name='received_transactions')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    type=models.CharField(max_length=50)
    description = models.TextField(blank=True)
    balance_sender_after = models.DecimalField(max_digits=15, decimal_places=2)
    balance_receiver_after = models.DecimalField(max_digits=15, decimal_places=2)

class Deposit(models.Model):
    card = models.ForeignKey(Cards, on_delete=models.CASCADE, related_name='deposits')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    percent = models.IntegerField() 

class Credit(models.Model):
    card = models.ForeignKey(Cards, on_delete=models.CASCADE, related_name='credits')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    percent = models.IntegerField()
