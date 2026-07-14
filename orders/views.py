from decimal import Decimal
from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from cart.views import get_user_cart
from .models import Order, OrderItem, Coupon, OrderStatusHistory
from .serializers import OrderSerializer, CheckoutSerializer

SHIPPING_COST = Decimal('5.00')
FREE_SHIPPING_THRESHOLD = Decimal('100.00')


class CheckoutView(APIView):
    """
    POST /api/orders/checkout/
    body: {full_name, email, phone, address, city, state, postal_code, country,
           payment_method, notes, coupon_code}
    Creates the order from the user's current cart. For 'card'/'wallet' methods,
    the Flutter app should follow up with POST /api/payments/process/<order_number>/
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart = get_user_cart(request.user)
        if not cart.items.exists():
            return Response({'detail': 'Your cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        subtotal = cart.subtotal
        shipping_cost = Decimal('0.00') if subtotal >= FREE_SHIPPING_THRESHOLD else SHIPPING_COST
        discount_amount = Decimal('0.00')
        applied_coupon = None

        coupon_code = data.get('coupon_code', '').strip()
        if coupon_code:
            coupon = Coupon.objects.filter(code__iexact=coupon_code).first()
            if coupon and coupon.is_valid() and subtotal >= coupon.minimum_order_amount:
                applied_coupon = coupon
                discount_amount = coupon.calculate_discount(subtotal)
            else:
                return Response({'coupon_code': 'Invalid, expired, or minimum order amount not met.'}, status=status.HTTP_400_BAD_REQUEST)

        for item in cart.items.select_related('product'):
            if item.quantity > item.product.stock:
                return Response(
                    {'detail': f'{item.product.name} only has {item.product.stock} units left in stock.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                full_name=data['full_name'], email=data['email'], phone=data['phone'],
                address=data['address'], city=data['city'], state=data['state'],
                postal_code=data['postal_code'], country=data['country'],
                payment_method=data['payment_method'], notes=data.get('notes', ''),
                coupon=applied_coupon, subtotal=subtotal, discount_amount=discount_amount,
                shipping_cost=shipping_cost, total=subtotal - discount_amount + shipping_cost,
            )

            for item in cart.items.select_related('product'):
                OrderItem.objects.create(
                    order=order, product=item.product, product_name=item.product.name,
                    price=item.product.current_price, quantity=item.quantity,
                )
                item.product.stock -= item.quantity
                item.product.save()

            if applied_coupon:
                applied_coupon.times_used += 1
                applied_coupon.save()

            OrderStatusHistory.objects.create(order=order, status='pending', note='Order placed via mobile app.')
            cart.items.all().delete()

        if order.payment_method == 'cod':
            order.status = 'processing'
            order.save()
            OrderStatusHistory.objects.create(order=order, status='processing', note='Cash on delivery order confirmed.')

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderListView(generics.ListAPIView):
    """GET /api/orders/  -> the logged-in user's order history"""
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class OrderDetailView(generics.RetrieveAPIView):
    """GET /api/orders/<order_number>/"""
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'order_number'

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class OrderTrackView(APIView):
    """GET /api/orders/<order_number>/track/"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, order_number):
        order = get_object_or_404(Order, order_number=order_number, user=request.user)
        return Response(OrderSerializer(order).data)
