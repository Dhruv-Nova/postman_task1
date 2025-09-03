from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from django.db.models import Q

from .models import Complaint
from .serializers import ComplaintSerializer, AdminComplaintSerializer
from .tasks import send_email_notification

class StandardPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_admin)

class IsStudentOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.student == request.user

class ComplaintListCreateAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardPagination
    
    @method_decorator(ratelimit(key='user', rate='5/min', block=True))
    def post(self, request):
        serializer = ComplaintSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        user = request.user
        is_admin = bool(user and user.is_authenticated and user.is_admin)
        
        if is_admin:
            queryset = Complaint.objects.all().order_by('-created_at')
            serializer = AdminComplaintSerializer
        else:
            queryset = Complaint.objects.filter(student=user).order_by('-created_at')
            serializer = ComplaintSerializer

        search_query = request.query_params.get('search', '')
        if search_query:
            queryset = queryset.filter(Q(title__icontains=search_query) | Q(description__icontains=search_query))

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request)

        if page is not None:
            serializer_data = serializer(page, many=True).data
            return paginator.get_paginated_response(serializer_data)
        
        return Response(serializer(queryset, many=True).data)

class ComplaintDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk):
        try:
            return Complaint.objects.get(pk=pk)
        except Complaint.DoesNotExist:
            return None

    def get(self, request, pk):
        complaint = self.get_object(pk)
        if not complaint:
            return Response(status=status.HTTP_404_NOT_FOUND)
        
        is_admin = bool(request.user and request.user.is_authenticated and request.user.is_admin)
        if not is_admin and complaint.student != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
            
        serializer = AdminComplaintSerializer if is_admin else ComplaintSerializer
        return Response(serializer(complaint).data)

    def put(self, request, pk):
        complaint = self.get_object(pk)
        if not complaint:
            return Response(status=status.HTTP_404_NOT_FOUND)
        
        self.check_object_permissions(request, complaint)
        
        serializer = ComplaintSerializer(complaint, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        complaint = self.get_object(pk)
        if not complaint:
            return Response(status=status.HTTP_404_NOT_FOUND)

        self.check_object_permissions(request, complaint)
        complaint.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class ComplaintResolveAPIView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        complaint = get_object_or_404(Complaint, pk=pk)
        new_status = request.data.get('status')
        
        if new_status not in ['In Progress', 'Resolved']:
            return Response({"error": "Invalid status. Must be 'In Progress' or 'Resolved'"}, status=status.HTTP_400_BAD_REQUEST)

        # Check if the status has changed
        if complaint.status != new_status:
            complaint.status = new_status
            complaint.save()
            send_email_notification(complaint.student.email, complaint.title, complaint.status)
        
        serializer = AdminComplaintSerializer(complaint)
        return Response(serializer.data)