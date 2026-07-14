from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from orders.models import Order, OrderStatusHistory
from .models import Payment
from .serializers import PaymentSerializer, CardPaymentInputSerializer


class ProcessPaymentView(APIView):
    """
    POST /api/payments/process/<order_number>/
    For payment_method == 'card', body: {card_name, card_number, expiry, cvv}
    For payment_method == 'wallet', no body needed - a single POST confirms it.
    Simulates a payment gateway - no real transactions occur.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, order_number):
        order = get_object_or_404(Order, order_number=order_number, user=request.user)

        if hasattr(order, 'payment') and order.payment.status == 'success':
            return Response(PaymentSerializer(order.payment).data)

        if order.payment_method == 'card':
            serializer = CardPaymentInputSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            payment, _ = Payment.objects.update_or_create(
                order=order,
                defaults={
                    'amount': order.total, 'method': 'card', 'status': 'success',
                    'card_last4': serializer.validated_data['card_number'][-4:],
                }
            )
        else:
            payment, _ = Payment.objects.update_or_create(
                order=order, defaults={'amount': order.total, 'method': order.payment_method, 'status': 'success'}
            )

        order.status = 'processing'
        order.save()
        OrderStatusHistory.objects.create(order=order, status='processing', note='Payment received (dummy gateway).')

        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)
