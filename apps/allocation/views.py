from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from apps.users.permissions import IsOperatorOrAdmin
from .services import AllocationEngineService

class TriggerAllocationView(APIView):
    """
    POST /api/allocation/run/ - Administrative execution hook
    """
    permission_classes = [IsAuthenticated, IsOperatorOrAdmin]

    def post(self, request):
        result = AllocationEngineService.run_allocation(actor=request.user)
        return Response(result, status=status.HTTP_200_OK)