from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from products.models import Product
from .models import Cart, CartItem
from .serializers import CartSerializer


def get_user_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


class CartView(APIView):
    """GET /api/cart/  -> the logged-in user's cart"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        cart = get_user_cart(request.user)
        return Response(CartSerializer(cart).data)


class CartAddView(APIView):
    """POST /api/cart/add/  body: {product_id, quantity}"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))
        product = get_object_or_404(Product, id=product_id, is_active=True)

        if quantity < 1:
            return Response({'detail': 'Quantity must be at least 1.'}, status=status.HTTP_400_BAD_REQUEST)
        if product.stock < quantity:
            return Response({'detail': f'Only {product.stock} units of {product.name} in stock.'}, status=status.HTTP_400_BAD_REQUEST)

        cart = get_user_cart(request.user)
        item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={'quantity': quantity})
        if not created:
            item.quantity = min(item.quantity + quantity, product.stock)
            item.save()

        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)


class CartUpdateView(APIView):
    """PUT /api/cart/update/<item_id>/  body: {quantity}"""
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request, item_id):
        cart = get_user_cart(request.user)
        item = get_object_or_404(CartItem, id=item_id, cart=cart)
        quantity = int(request.data.get('quantity', 1))

        if quantity <= 0:
            item.delete()
            return Response(CartSerializer(cart).data)

        if quantity > item.product.stock:
            return Response({'detail': f'Only {item.product.stock} units available.'}, status=status.HTTP_400_BAD_REQUEST)

        item.quantity = quantity
        item.save()
        return Response(CartSerializer(cart).data)


class CartRemoveView(APIView):
    """DELETE /api/cart/remove/<item_id>/"""
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, item_id):
        cart = get_user_cart(request.user)
        deleted, _ = CartItem.objects.filter(id=item_id, cart=cart).delete()
        if not deleted:
            return Response({'detail': 'Cart item not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(CartSerializer(cart).data)


class CartClearView(APIView):
    """DELETE /api/cart/clear/"""
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        cart = get_user_cart(request.user)
        cart.items.all().delete()
        return Response(CartSerializer(cart).data)
