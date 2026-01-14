from django.db import models
from django.contrib.auth import get_user_model
import json

User = get_user_model()


class TagCategory(models.Model):
    name = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

class Tag(models.Model):
    name = models.CharField(max_length=50)
    category = models.ForeignKey(TagCategory, on_delete=models.CASCADE, related_name="tags")
    
    def __str__(self):
        return self.name


class KnowledgeItem(models.Model):
    
    class StatusOption(models.TextChoices):
        UPLOADED = "UPLOADED", "Uploaded"
        DRAFT = "DRAFT", "Draft"
        IN_REVIEW = "IN_REVIEW", "In Review"
        CHANGES_REQUESTED = "CHANGES_REQUESTED", "Changes Requested"
        APPROVED = "APPROVED", "Approved"
        PUBLISHED = "PUBLISHED", "Published"
        REJECTED = "REJECTED", "Rejected"    
    
    
    title = models.CharField(max_length=255)
    summary = models.TextField(blank=True, null=True)
    s3_key = models.CharField(max_length=512)
    file_url = models.URLField(max_length=1024)
    tags = models.ManyToManyField(Tag, blank=True, null=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=30, choices=StatusOption, default="UPLOADED")
    
    exact_duplicate = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):  
        return self.title


class KnowledgeItemMetadata(models.Model):
    knowledge_item = models.OneToOneField(KnowledgeItem, on_delete=models.CASCADE)
    content_hash = models.CharField(max_length=300, blank=True)
    file_size = models.PositiveIntegerField(default=0)
    has_pii = models.BooleanField(default=False)
    

class KnowledgeItemSemanticMetadata(models.Model):
    knowledge_item = models.OneToOneField(
        "KnowledgeItem",
        on_delete=models.CASCADE,
        related_name="semantic_metadata"
    )
    embedding_json = models.TextField()  # embedding stored as JSON string
    last_embedded_at = models.DateTimeField(auto_now_add=True)
    similarity_score = models.FloatField(null=True, blank=True)  # latest similarity
    similar_to = models.ForeignKey(
        "KnowledgeItem",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="similar_items"
    )

    @property
    def embedding(self):
        return json.loads(self.embedding_json)

    @embedding.setter
    def embedding(self, value):
        self.embedding_json = json.dumps(value)