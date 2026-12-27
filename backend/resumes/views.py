import pymupdf

from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser

from django.db import transaction
from django.db.models import Max

from .models import Resume
from .serializers import ResumeUploadSerializer
from .parser import parse_resume


class ResumeUploadView(APIView):

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):

        serializer = ResumeUploadSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        uploaded_file = serializer.validated_data['file']
        uploaded_file.seek(0)

        try:
            document = pymupdf.open(
                stream=uploaded_file.read(),
                filetype="pdf"
            )

            try:
                extracted_text = "\n".join(
                    page.get_text("text")
                    for page in document
                )
            finally:
                document.close()

        except Exception:
            return Response(
                {"error": "Unable to extract text from resume."},
                status=status.HTTP_400_BAD_REQUEST
            )

        finally:
            uploaded_file.seek(0)

        if not extracted_text.strip():
            return Response(
                {
                    "error": (
                        "No readable text found in PDF. "
                        "Please upload a text-based resume."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        parsed_data = parse_resume(extracted_text)

        with transaction.atomic():

            latest_version = Resume.objects.filter(
                user=request.user
            ).aggregate(Max('version'))['version__max'] or 0

            Resume.objects.filter(
                user=request.user,
                is_active=True
            ).update(is_active=False)

            resume = serializer.save(
                user=request.user,
                original_filename=uploaded_file.name,
                version=latest_version + 1,
                is_active=True,
                extracted_text=extracted_text,
                parsed_data=parsed_data
            )

        return Response(
            {
                "message": "Resume uploaded and processed successfully.",
                "resume": ResumeUploadSerializer(resume).data,
                "extracted_text_length": len(extracted_text)
            },
            status=status.HTTP_201_CREATED
        )

class ResumeListView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        resumes = Resume.objects.filter(
            user=request.user
        ).order_by('-created_at')

        serializer = ResumeUploadSerializer(
            resumes,
            many=True
        )

        return Response(serializer.data)


class ResumeDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):

        resume = get_object_or_404(
            Resume,
            pk=pk,
            user=request.user
        )

        return Response({
            "id": resume.id,
            "original_filename": resume.original_filename,
            "version": resume.version,
            "is_active": resume.is_active,
            "parsed_data": resume.parsed_data,
            "created_at": resume.created_at
        })