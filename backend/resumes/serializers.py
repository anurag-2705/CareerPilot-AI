from rest_framework import serializers
from .models import Resume
import pymupdf


class ResumeUploadSerializer(serializers.ModelSerializer):

    file = serializers.FileField(
        required=True,
        write_only=True
    )

    class Meta:
        model = Resume
        fields = [
            'id',
            'original_filename',
            'file',
            'version',
            'is_active',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'original_filename',
            'version',
            'is_active',
            'created_at',
        ]

    def validate_file(self, uploaded_file):

        # Maximum file size: 5 MB
        max_size = 5 * 1024 * 1024

        if uploaded_file.size > max_size:
            raise serializers.ValidationError(
                "Resume file must be smaller than 5 MB."
            )

        # Check file extension
        if not uploaded_file.name.lower().endswith('.pdf'):
            raise serializers.ValidationError(
                "Only PDF files are allowed."
            )

        # Check PDF signature
        uploaded_file.seek(0)
        file_header = uploaded_file.read(5)
        uploaded_file.seek(0)

        if file_header != b'%PDF-':
            raise serializers.ValidationError(
                "Invalid PDF file."
            )

        # Verify PDF using PyMuPDF
        try:
            pdf_bytes = uploaded_file.read()

            document = pymupdf.open(
                stream=pdf_bytes,
                filetype="pdf"
            )

            if document.needs_pass:
                raise serializers.ValidationError(
                    "Password-protected PDFs are not allowed."
                )

            if document.page_count == 0:
                raise serializers.ValidationError(
                    "PDF contains no pages."
                )

            if document.page_count > 15:
                raise serializers.ValidationError(
                    "Resume cannot contain more than 15 pages."
                )

            document.close()

        except serializers.ValidationError:
            raise

        except Exception:
            raise serializers.ValidationError(
                "Unable to read this PDF. Please upload a valid PDF."
            )

        finally:
            uploaded_file.seek(0)

        return uploaded_file