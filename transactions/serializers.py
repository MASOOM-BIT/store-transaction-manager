from rest_framework import serializers
from .models import Transaction
from authentication.models import PINUser


class PINUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = PINUser
        fields = ['pin']
        extra_kwargs = {
            'pin': {'write_only': True}
        }


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['id', 'transaction_type', 'remark', 'amount', 'timestamp', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        # Set the user from the request context
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class TransactionListSerializer(serializers.ModelSerializer):
    """Simplified serializer for list views"""
    class Meta:
        model = Transaction
        fields = ['id', 'transaction_type', 'remark', 'amount', 'timestamp']


class LoginSerializer(serializers.Serializer):
    pin = serializers.CharField(max_length=6, min_length=4)
    
    def validate_pin(self, value):
        if not value.isdigit():
            raise serializers.ValidationError("PIN must contain only digits")
        return value
