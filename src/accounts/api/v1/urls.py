from django.urls import path
from .views import UserRegisterAPIView, UserLoginAPIView, UserLogoutAPIView, UserListAPIView, RegionListAPIView

urlpatterns= [
   path('register/', UserRegisterAPIView.as_view()),
   path('login/', UserLoginAPIView.as_view()),
   path('logout/', UserLogoutAPIView.as_view()),
   path('users/', UserListAPIView.as_view()),
   
   path('regions/', RegionListAPIView.as_view()),
   
]