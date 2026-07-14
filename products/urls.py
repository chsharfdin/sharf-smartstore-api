from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('brands/', views.BrandListView.as_view(), name='brand_list'),

    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('products/featured/', views.FeaturedProductListView.as_view(), name='product_featured'),
    path('products/<slug:slug>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('products/<slug:slug>/reviews/', views.AddReviewView.as_view(), name='add_review'),

    path('wishlist/', views.WishlistView.as_view(), name='wishlist'),
    path('wishlist/<int:product_id>/', views.WishlistRemoveView.as_view(), name='wishlist_remove'),
]
