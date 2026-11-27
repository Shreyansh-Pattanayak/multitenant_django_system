from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from tenants.models import Tenant

class TenantMiddleware(MiddlewareMixin):
    """
    Middleware to resolve the Tenant for every incoming request 
    via the 'X-Tenant-ID' HTTP header.
    """
    def process_request(self, request):
        # Allow requests to open endpoints (like admin or schema) to pass through
        if request.path.startswith('/admin/'):
            request.tenant = None
            return None

        tenant_id = request.headers.get('X-Tenant-ID')
        
        # If user is authenticated, default to user's assigned tenant
        if not tenant_id and hasattr(request, 'user') and request.user.is_authenticated:
            request.tenant = request.user.tenant
            return None

        if tenant_id:
            try:
                request.tenant = Tenant.objects.get(id=tenant_id, is_active=True)
            except (Tenant.DoesNotExist, ValueError):
                return JsonResponse(
                    {"detail": "Invalid or inactive Tenant ID provided in X-Tenant-ID header."}, 
                    status=400
                )
        else:
            request.tenant = None

        return None