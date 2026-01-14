from django.contrib import admin
from .models import KnowledgeItem, KnowledgeItemSemanticMetadata
from .services import find_similar_documents, cosine_similarity
import json
from .models import Tag, TagCategory

# Register your models here.

admin.site.register([Tag, TagCategory])


@admin.action(description="Run similarity check for selected documents")
def run_similarity(modeladmin, request, queryset):
    for item in queryset:
        try:
            meta = item.semantic_metadata
            new_embedding = meta.embedding
            similar_items = find_similar_documents(new_embedding, threshold=0.6)
            if similar_items:
                # Take the highest-scoring document
                best_item, best_score = max(similar_items, key=lambda x: x[1])
                meta.similar_to = best_item
                meta.similarity_score = best_score
                meta.save(update_fields=["similar_to", "similarity_score"])
        except KnowledgeItemSemanticMetadata.DoesNotExist:
            continue

@admin.register(KnowledgeItem)
class KnowledgeItemAdmin(admin.ModelAdmin):
    list_display = ["title", "uploaded_by", "created_at"]
    actions = [run_similarity]