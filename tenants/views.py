from django.shortcuts import render
from rest_framework import viewsets, permissions
from tenants.models import Tenant
from tenants.serializers import TenantSerializer
from users.permissions import IsAdminOrManager

class TenantViewSet(viewsets.ModelViewSet):
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrManager]