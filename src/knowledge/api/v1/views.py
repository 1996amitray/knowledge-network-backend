import uuid
import os
import boto3
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.db.models import Prefetch

from knowledge.models import Tag, TagCategory, KnowledgeItem
from knowledge.api.v1.serializers import KnowledgeItemCreateSerializer, KnowledgeItemSerializer, TagCategorySerializer, \
    KnowledgeItemListSerializer
from knowledge.services import upload_knowledge_item, create_semantic_metadata, extract_text_from_file


class TagCategoryListAPIView(ListAPIView):
    serializer_class = TagCategorySerializer

    def get_queryset(self):
        return TagCategory.objects.prefetch_related(
            Prefetch("tags", queryset=Tag.objects.order_by("name"))
        )

class KnowledgeUploadView(APIView):
    permission_classes = permissions.IsAuthenticated,

    def post(self, request):
        file = request.FILES.get("file")
        if not file:
            return Response(
                {"error": "File is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = KnowledgeItemCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        document_text = extract_text_from_file(file)  # implement for PDF/TXT/DOCX
        

        knowledge_item = upload_knowledge_item(
            file=file,
            validated_data=serializer.validated_data,
            user=request.user,
        )
        

        # Step 7: Create semantic metadata & similarity
        create_semantic_metadata(
            knowledge_item=knowledge_item,
            document_text=document_text
        )


        return Response(
            KnowledgeItemSerializer(knowledge_item).data,
            status=status.HTTP_201_CREATED,
        )


class KnowledgeItemListView(APIView):
    
    permission_classes = permissions.IsAuthenticated,
    
    def get(self, request):
        items = KnowledgeItem.objects.filter(uploaded_by=request.user)
        
        serializer = KnowledgeItemListSerializer(items, many=True)
        return Response(
            serializer.data
        )
        
        
