from django.shortcuts import render
from rest_framework import viewsets, permissions, exceptions
from resources.models import Resource
from resources.serializers import ResourceSerializer

class ResourceViewSet(viewsets.ModelViewSet):
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """
        Database Isolation: Only return resources belonging to the active request tenant.
        """
        tenant = getattr(self.request, 'tenant', None)
        if not tenant:
            # Fallback to authenticated user's assigned tenant
            tenant = self.request.user.tenant

        if not tenant:
            raise exceptions.ValidationError({"detail": "No active tenant context found."})

        # Optimizing query using select_related to avoid N+1 issues
        return Resource.objects.filter(tenant=tenant).select_related('tenant', 'created_by')

    def perform_create(self, serializer):
        """
        Automatically bind the new resource to the current request tenant and creator.
        """
        tenant = getattr(self.request, 'tenant', None) or self.request.user.tenant
        if not tenant:
            raise exceptions.ValidationError({"detail": "Cannot create resource without an active tenant."})
        
        serializer.save(tenant=tenant, created_by=self.request.user)