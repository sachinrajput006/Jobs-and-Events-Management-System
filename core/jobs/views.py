from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from django.shortcuts import get_object_or_404
from .models import Job, Application
from .serializers import JobSerializer, ApplicationSerializer

class JobListView(generics.ListCreateAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer

    def get_queryset(self):
        queryset = Job.objects.all()
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(title__icontains=search) | queryset.filter(description__icontains=search) | queryset.filter(company__icontains=search)
        return queryset

class JobDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def apply_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if Application.objects.filter(user=request.user, job=job).exists():
        return Response({'error': 'Already applied for this job'}, status=status.HTTP_400_BAD_REQUEST)
    application = Application.objects.create(user=request.user, job=job)
    serializer = ApplicationSerializer(application)
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_application(request, application_id):
    application = get_object_or_404(Application, id=application_id, user=request.user)
    application.delete()
    return Response({'message': 'Application deleted'}, status=status.HTTP_204_NO_CONTENT)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_applications(request):
    applications = Application.objects.filter(user=request.user)
    serializer = ApplicationSerializer(applications, many=True)
    return Response(serializer.data)
