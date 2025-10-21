from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.UserRegistrationAPIView.as_view(), name='register'),
    path('login/', views.UserLoginAPIView.as_view(), name='login'),
    path('logout/', views.UserLogoutAPIView.as_view(), name='logout'),

    path('products/', views.ProductListCreateAPIView.as_view(), name='product-list-create'),
    path('products/<uuid:pk>/', views.ProductRetrieveUpdateDestroyAPIView.as_view(), name='product-retrieve-update-destroy'),

    path('cart/', views.ShoppingCartRetrieveUpdateAPIView.as_view(), name='shoppingcart-retrieve-update'),
    path('cart/add/<uuid:product_id>/', views.AddItemToCartAPIView.as_view(), name='add-item-to-cart'),
    path('cart/remove/<uuid:product_id>/', views.RemoveItemFromCartAPIView.as_view(), name='remove-item-from-cart'),
    path('cart/update/<uuid:product_id>/', views.UpdateItemQuantityAPIView.as_view(), name='update-item-quantity'),
    path('cart/clear/', views.ClearCartAPIView.as_view(), name='clear-cart'),

    path('orders/', views.OrderListCreateAPIView.as_view(), name='order-list-create'),
    path('orders/<uuid:pk>/', views.OrderRetrieveUpdateDestroyAPIView.as_view(), name='order-retrieve-update-destroy'),

    path('payments/', views.PaymentCreateAPIView.as_view(), name='payment-create'),
    path('payments/<uuid:pk>/', views.PaymentRetrieveUpdateDestroyAPIView.as_view(), name='payment-retrieve-update-destroy'),

    path('reviews/', views.ReviewCreateAPIView.as_view(), name='review-create'),
    path('reviews/<uuid:pk>/', views.ReviewRetrieveUpdateDestroyAPIView.as_view(), name='review-retrieve-update-destroy'),
    path('products/<uuid:product_id>/reviews/', views.ProductReviewsAPIView.as_view(), name='product-reviews'),

    path('profile/', views.UserProfileRetrieveUpdateAPIView.as_view(), name='user-profile-retrieve-update'),
]