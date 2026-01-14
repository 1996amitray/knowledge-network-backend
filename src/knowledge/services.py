import os
import uuid
import hashlib
import boto3, certifi
from django.conf import settings
from django.db import transaction
from numpy import dot
from numpy.linalg import norm

from datetime import datetime
from sentence_transformers import SentenceTransformer

import os
import json
from PyPDF2 import PdfReader
from docx import Document

model = SentenceTransformer("all-MiniLM-L6-v2")  # load model once at module level


from .models import KnowledgeItem, KnowledgeItemMetadata, KnowledgeItemSemanticMetadata


def _calculate_file_hash(file_obj):
    hasher = hashlib.sha256()
    for chunk in file_obj.chunks():
        hasher.update(chunk)
    file_obj.seek(0)
    return hasher.hexdigest()


def _check_hash_collision(content_hash):
    existing_metadata = (
        KnowledgeItemMetadata.objects
        .select_related("knowledge_item")
        .filter(content_hash=content_hash)
        .order_by("id")
        .first()
    )

    if not existing_metadata:
        return None

    return existing_metadata.knowledge_item
    

def _create_metadata(knowledge_item, content_hash, file):
    
    original_item = _check_hash_collision(content_hash)

    if original_item:
        knowledge_item.exact_duplicate = original_item
        knowledge_item.save(update_fields=["exact_duplicate"])
        
    KnowledgeItemMetadata.objects.create(
        knowledge_item=knowledge_item,
        content_hash=content_hash,
        file_size=file.size,
        has_pii=False,
    )

def extract_text_from_file(file_obj):
    """
    Given a Django UploadedFile, extract its text content.
    Supports: PDF (.pdf), Word (.docx), plain text (.txt)
    Returns: string
    """
    filename = file_obj.name.lower()

    # Reset pointer to start
    file_obj.seek(0)

    # PDF
    if filename.endswith(".pdf"):
        text = ""
        reader = PdfReader(file_obj)
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()

    # Word DOCX
    elif filename.endswith(".docx"):
        doc = Document(file_obj)
        text = "\n".join([p.text for p in doc.paragraphs])
        return text.strip()

    # Plain text
    elif filename.endswith(".txt"):
        return file_obj.read().decode("utf-8", errors="ignore").strip()

    else:
        raise ValueError("Unsupported file type. Only PDF, DOCX, TXT are allowed.")


def create_semantic_metadata(knowledge_item, document_text, threshold=0.8):
    """
    1. Generate embedding
    """
    embedding = model.encode(document_text).tolist()

    meta = KnowledgeItemSemanticMetadata.objects.create(
        knowledge_item=knowledge_item,
        embedding=embedding,
    )
    return meta


@transaction.atomic
def upload_knowledge_item(*, file, validated_data, user):
    """
    Handles:
    - S3 upload
    - KnowledgeItem creation
    - Metadata creation

    Returns: KnowledgeItem
    """
    
    tags = validated_data.pop("tags", [])
    content_hash = _calculate_file_hash(file)

    # ---- S3 upload ----
    filename = os.path.basename(file.name).replace(" ", "_")
    s3_key = f"knowledge/{uuid.uuid4()}_{filename}"
    file_url = (
        f"https://{settings.AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com/{s3_key}"
    )

    s3 = boto3.client(
        "s3",
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        region_name=settings.AWS_S3_REGION_NAME,
        verify=certifi.where()
    )

    s3.upload_fileobj(file, settings.AWS_STORAGE_BUCKET_NAME, s3_key)

    # ---- DB create ----
    knowledge_item = KnowledgeItem.objects.create(
        **validated_data,
        s3_key=s3_key,
        file_url=file_url,
        uploaded_by=user,
        status=KnowledgeItem.StatusOption.UPLOADED,
    )
    
    if tags:
        knowledge_item.tags.set(tags)

    # create MetaData
    
    _create_metadata(knowledge_item, content_hash, file)

    return knowledge_item



def cosine_similarity(a, b):
    return dot(a, b) / (norm(a) * norm(b))

def find_similar_documents(new_embedding, threshold=0.8):

    similar_items = []
    for meta in KnowledgeItemSemanticMetadata.objects.all():
        existing_embedding = json.loads(meta.embedding_json)
        score = cosine_similarity(new_embedding, existing_embedding)
        if score >= threshold:
            similar_items.append((meta.knowledge_item, score))

    return similar_items