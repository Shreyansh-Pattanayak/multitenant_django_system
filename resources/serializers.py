from rest_framework import serializers
from resources.models import Resource

class ResourceSerializer(serializers.ModelSerializer):
    created_by_email = serializers.EmailField(source='created_by.email', read_only=True)

    class Meta:
        model = Resource
        fields = ['id', 'tenant', 'title', 'description', 'status', 'created_by', 'created_by_email', 'created_at', 'updated_at']
        read_only_fields = ['id', 'tenant', 'created_by', 'created_at', 'updated_at']