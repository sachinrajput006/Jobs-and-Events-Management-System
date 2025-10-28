from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import Event, Registration
from .serializers import EventSerializer, RegistrationSerializer

class EventListView(generics.ListAPIView):
    queryset = Event.objects.filter(approved=True)
    serializer_class = EventSerializer

    def get_queryset(self):
        queryset = Event.objects.filter(approved=True)
        date = self.request.query_params.get('date', None)
        location = self.request.query_params.get('location', None)
        if date:
            queryset = queryset.filter(date=date)
        if location:
            queryset = queryset.filter(location__icontains=location)
        return queryset

class EventCreateView(generics.CreateAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Event.objects.all()
        return Event.objects.filter(created_by=self.request.user)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def register_event(request, event_id):
    event = get_object_or_404(Event, id=event_id, approved=True)
    if Registration.objects.filter(user=request.user, event=event).exists():
        return Response({'error': 'Already registered for this event'}, status=status.HTTP_400_BAD_REQUEST)
    if event.registered_count >= event.capacity:
        return Response({'error': 'Event is full'}, status=status.HTTP_400_BAD_REQUEST)
    registration = Registration.objects.create(user=request.user, event=event)
    serializer = RegistrationSerializer(registration)
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def cancel_registration(request, registration_id):
    registration = get_object_or_404(Registration, id=registration_id, user=request.user)
    registration.delete()
    return Response({'message': 'Registration cancelled'}, status=status.HTTP_204_NO_CONTENT)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_event(request, event_id):
    if not request.user.is_staff:
        return Response({'error': 'Only admins can approve events'}, status=status.HTTP_403_FORBIDDEN)
    event = get_object_or_404(Event, id=event_id)
    event.approved = True
    event.save()
    return Response({'message': 'Event approved'}, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_registrations(request):
    registrations = Registration.objects.filter(user=request.user)
    serializer = RegistrationSerializer(registrations, many=True)
    return Response(serializer.data)
