from django.contrib.auth import get_user_model

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token 
from rest_framework.permissions import IsAuthenticated


from .serializers import UserRegisterSerializer, UserLoginSerializer, UserListSerializer, RegionListSerializer
from accounts.models import Region

User = get_user_model()

class UserRegisterAPIView(APIView):
    
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'User registered successfully!'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserLoginAPIView(APIView):
    
    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            token, _ = Token.objects.get_or_create(user=user)
            return Response({'token':token.key})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserLogoutAPIView(APIView):
    
    permission_classes = IsAuthenticated,
    
    def post(self, request):
        request.user.auth_token.delete()
        return Response({"message": "Logged out successfully"})


class UserListAPIView(APIView):
    
    permission_classes = IsAuthenticated,
    
    def get(self, request):
        users = User.objects.all()
        serializer = UserListSerializer(users, many=True)
        return Response(serializer.data)
    
    
class RegionListAPIView(APIView):
    
    def get(self, request):
        regions = Region.objects.all()
        serializer = RegionListSerializer(regions, many=True)
        return Response(serializer.data)