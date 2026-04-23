from .models import Users, Accounts,Transaction, Cards, Credit, Deposit
from rest_framework import serializers
from django.db import transaction 

class CardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cards
        fields = ['id', 'account', 'card_token', 'balance', 'pin']
        extra_kwargs = {
            'pin': {'write_only': True}, 
            'account': {'read_only': True}, 
            'balance': {'read_only': True}
        }

    def validate_pin(self, value):
        if not (1000 <= value <= 9999):
            raise serializers.ValidationError("PIN-код должен состоять из 4 цифр.")
        return value

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['account'] = user.account
        return super().create(validated_data)

class AccountSerializer(serializers.ModelSerializer):
    phone_number = serializers.ReadOnlyField(source='user.phone_number')
    cards = CardSerializer(many=True, read_only=True)

    class Meta:
        model = Accounts
        fields = [
            'id', 'phone_number','passport_id','balance','cards'
        ]
        read_only_fields = ['balance'] 

    def validate_passport_id(self, value):
        if len(str(value)) < 7:
            raise serializers.ValidationError("Passport ID слишком короткий.")
        return value




class TransactionSerializer(serializers.ModelSerializer):
    sender_card_id = serializers.IntegerField(write_only=True)
    receiver_phone = serializers.BigIntegerField(write_only=True, required=False)
    receiver_card = serializers.BigIntegerField(write_only=True, required=False)

    class Meta:
        model = Transaction
        fields = [
            'id', 'sender_card_id', 'receiver_phone', 'receiver_card', 'amount', 
            'type', 'description', 'created_at', 'balance_sender_after'
        ]
        read_only_fields = ['balance_sender_after', 'created_at', 'type']

    def validate(self, data):
        phone = data.get('receiver_phone')
        card_token = data.get('receiver_card')
        amount = data.get('amount')
        user = self.context['request'].user

        try:
            sender_card = Cards.objects.get(id=data.get('sender_card_id'), account__user=user)
            data['sender_card_obj'] = sender_card
        except Cards.DoesNotExist:
            raise serializers.ValidationError("Ваша карта не найдена.")

        if not phone and not card_token:
            raise serializers.ValidationError("Укажите номер телефона или карты получателя.")
        
        if phone:
            try:
                receiver_acc = Accounts.objects.get(user__phone_number=phone)
                data['type'] = 'BY_PHONE'
            except Accounts.DoesNotExist:
                raise serializers.ValidationError("Пользователь с таким номером не найден.")
        else:
            try:
                card = Cards.objects.get(card_token=card_token)
                receiver_acc = card.account
                data['receiver_card_obj'] = card 
                data['type'] = 'BY_CARD'
            except Cards.DoesNotExist:
                raise serializers.ValidationError("Карта получателя не найдена.")

        if amount <= 0:
            raise serializers.ValidationError("Сумма должна быть положительной.")

        data['receiver_account'] = receiver_acc
        return data

    def create(self, validated_data):
        sender_card = validated_data.pop('sender_card_obj')
        sender_acc = sender_card.account
        receiver_acc = validated_data['receiver_account']
        receiver_card = validated_data.get('receiver_card_obj') # Может быть None
        
        amount = validated_data['amount']

        if sender_acc == receiver_acc:
            raise serializers.ValidationError("Нельзя переводить самому себе.")
        
        if sender_card.balance < amount:
            raise serializers.ValidationError("Недостаточно средств на выбранной карте.")

        with transaction.atomic():
            sender_card.balance -= amount
            sender_card.save()
            sender_acc.balance -= amount
            sender_acc.save()

            receiver_acc.balance += amount
            receiver_acc.save()
            
            target_card = receiver_card or receiver_acc.cards.first()
            if target_card:
                target_card.balance += amount
                target_card.save()

            return Transaction.objects.create(
                sender=sender_acc,
                receiver=receiver_acc,
                amount=amount,
                type=validated_data['type'], 
                description=validated_data.get('description', ''),
                balance_sender_after=sender_acc.balance,
                balance_receiver_after=receiver_acc.balance
            )



class DepositSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deposit
        fields = ['id', 'card', 'amount', 'percent']
        read_only_fields = ['percent'] 

    def validate(self, data):
        if data['card'].account.user != self.context['request'].user:
            raise serializers.ValidationError("Это не ваша карта.")
        
        if data['card'].balance < data['amount']:
            raise serializers.ValidationError("Недостаточно средств на карте.")
        return data

    def create(self, validated_data):
        card = validated_data['card']
        amount = validated_data['amount']

        with transaction.atomic():
            card.balance -= amount 
            card.save()
            
            validated_data['percent'] = 12
            return super().create(validated_data)


class CreditSerializer(serializers.ModelSerializer):
    class Meta:
        model = Credit
        fields = ['id', 'card', 'amount', 'percent']
        read_only_fields = ['percent']

    def validate(self, data):
        if data['card'].account.user != self.context['request'].user:
            raise serializers.ValidationError("Вы не можете взять кредит на чужую карту.")
        return data

    def create(self, validated_data):
        card = validated_data['card']
        amount = validated_data['amount']

        with transaction.atomic():
            card.balance += amount 
            card.save()
            
            validated_data['percent'] = 12
            return super().create(validated_data)

