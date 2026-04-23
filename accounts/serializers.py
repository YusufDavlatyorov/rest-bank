from django.db import transaction
from rest_framework import serializers
from .models import Users
from bank.models import Accounts


class RegistrationUser(serializers.ModelSerializer):
    passport_id = serializers.IntegerField(write_only=True)
    first_name = serializers.CharField(write_only=True)
    last_name = serializers.CharField(write_only=True)

    class Meta:
        model = Users
        fields = ('username', 'phone_number', 'password', 'role', 'passport_id', 'first_name', 'last_name')
        extra_kwargs = {
            'password': {'write_only': True},
            'role': {'read_only': True}
        }

    def validate_passport_id(self, value):
        if Accounts.objects.filter(passport_id=value).exists():
            raise serializers.ValidationError("Этот паспорт уже зарегистрирован.")
        return value

    def create(self, validated_data):
        passport_id = validated_data.pop('passport_id')
    

        with transaction.atomic():
            user = Users.objects.create_user(**validated_data)
            
            Accounts.objects.create(
                user=user, 
                passport_id=passport_id, 
                balance=0.00
            )
        return user


