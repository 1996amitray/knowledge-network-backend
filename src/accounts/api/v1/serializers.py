from django.contrib.auth import authenticate

from rest_framework import serializers
from accounts.models import CustomUser, Region
from knowledge.models import KnowledgeItem


class UserRegisterSerializer(serializers.ModelSerializer):
    
    region = serializers.PrimaryKeyRelatedField(
        queryset=Region.objects.all(),
        required=False,
        allow_null=True
    )
    
    class Meta:
        model = CustomUser
        fields = 'email', 'password', 'first_name', 'last_name', 'region'
        extra_kwargs = {
            'password': {'write_only': True}
        }
    
    def create(self, validated_data):
        # Use create_user to hash password
        user = CustomUser.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            region=validated_data.get('region')
        )
        return user


class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            # Authenticate user
            user = authenticate(username=email, password=password)
            if not user:
                raise serializers.ValidationError("Invalid email or password.")
            
        else:
            raise serializers.ValidationError("Both email and password are required.")

        attrs['user'] = user
        return attrs

class UserListSerializer(serializers.ModelSerializer):
    points = serializers.SerializerMethodField()
    
    class Meta:
        model = CustomUser
        fields = 'email', 'first_name', 'last_name', 'region', 'points'
        
    def get_points(self, obj):
        # Count approved KnowledgeItems by this user
        approved_count = KnowledgeItem.objects.filter(
            uploaded_by=obj,
            status=KnowledgeItem.StatusOption.APPROVED
        ).count()

        return approved_count * 10
        
class RegionListSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Region
        fields = '__all__'