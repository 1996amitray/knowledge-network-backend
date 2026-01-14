from rest_framework import serializers
from knowledge.models import KnowledgeItem, Tag, TagCategory

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name")


class TagCategorySerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = TagCategory
        fields = ("id", "name", "description", "tags")



class KnowledgeItemCreateSerializer(serializers.ModelSerializer):
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        required=False
    )

    class Meta:
        model = KnowledgeItem
        fields = ["title", "summary", "tags"]


class KnowledgeItemSerializer(serializers.ModelSerializer):
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        required=False
    )

    class Meta:
        model = KnowledgeItem
        fields = [
            "id", "title", "summary", "tags",
            "s3_key", "file_url",
            "uploaded_by", "created_at"
        ]
        read_only_fields = [
            "id", "s3_key", "file_url",
            "uploaded_by", "created_at"
        ]

class KnowledgeItemListSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = KnowledgeItem
        fields = 'title', 'summary', 'status'