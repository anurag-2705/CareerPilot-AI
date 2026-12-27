from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.shortcuts import get_object_or_404

from .models import StudentProfile
from .serializers import StudentProfileSerializer


class StudentProfileView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    # GET: View logged-in user's profile
    def get(self, request):

        profile = get_object_or_404(
            StudentProfile,
            user=request.user
        )

        serializer = StudentProfileSerializer(profile)

        return Response(serializer.data)

    # POST: Create a new profile
    def post(self, request):

        if StudentProfile.objects.filter(user=request.user).exists():
            return Response(
                {"message": "Profile already exists."},
                status=status.HTTP_409_CONFLICT
            )

        serializer = StudentProfileSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(user=request.user)

            return Response(
                {
                    "message": "Profile created successfully!",
                    "profile": serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # PUT: Complete profile update
    def put(self, request):

        profile = get_object_or_404(
            StudentProfile,
            user=request.user
        )

        serializer = StudentProfileSerializer(
            profile,
            data=request.data
        )

        if serializer.is_valid():
            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # PATCH: Partial profile update
    def patch(self, request):

        profile = get_object_or_404(
            StudentProfile,
            user=request.user
        )

        serializer = StudentProfileSerializer(
            profile,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )