from django.urls import path
from .views import KnowledgeUploadView, TagCategoryListAPIView, KnowledgeItemListView

urlpatterns = [
    path("tag-categories/", TagCategoryListAPIView.as_view()),
    path('knowledge-upload/', KnowledgeUploadView.as_view()),
    path('knowledge/', KnowledgeItemListView.as_view()),
    
]