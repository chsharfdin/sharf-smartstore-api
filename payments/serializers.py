from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['transaction_id', 'amount', 'method', 'status', 'card_last4', 'created_at']


class CardPaymentInputSerializer(serializers.Serializer):
    """Input for POST /api/payments/process/<order_number>/ when payment_method == 'card'."""
    card_name = serializers.CharField(max_length=100)
    card_number = serializers.CharField(max_length=19, min_length=12)
    expiry = serializers.CharField(max_length=5)
    cvv = serializers.CharField(max_length=4, min_length=3)

    def validate_card_number(self, value):
        digits = value.replace(' ', '')
        if not digits.isdigit() or not (12 <= len(digits) <= 19):
            raise serializers.ValidationError('Enter a valid card number.')
        return digits

    def validate_cvv(self, value):
        if not value.isdigit():
            raise serializers.ValidationError('CVV must be numeric.')
        return value
