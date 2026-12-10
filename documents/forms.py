
import os
import zipfile
from io import BytesIO

from django import forms
from .models import Document


class DocumentUploadForm(forms.ModelForm):

    class Meta:
        model = Document
        fields = ['title', 'file']

    def clean_file(self):
        uploaded_file = self.cleaned_data.get('file')

        if not uploaded_file:
            return uploaded_file

        # 1. Allowed file extensions
        allowed_extensions = {
            '.pdf', '.docx', '.doc',
            '.txt', '.png', '.jpg', '.jpeg'
        }

        extension = os.path.splitext(
            uploaded_file.name
        )[1].lower()

        if extension not in allowed_extensions:
            raise forms.ValidationError(
                'This file type is not allowed.'
            )

        # 2. Maximum file size: 10 MB
        if uploaded_file.size > 10 * 1024 * 1024:
            raise forms.ValidationError(
                'File size must not exceed 10 MB.'
            )

        # 3. Read actual file contents
        uploaded_file.seek(0)
        header = uploaded_file.read(16)
        uploaded_file.seek(0)

        # 4. Validate file signatures
        if extension == '.pdf':
            valid = header.startswith(b'%PDF-')

        elif extension == '.png':
            valid = header.startswith(
                b'\x89PNG\r\n\x1a\n'
            )

        elif extension in {'.jpg', '.jpeg'}:
            valid = header.startswith(b'\xff\xd8\xff')

        elif extension == '.doc':
            valid = header.startswith(
                bytes.fromhex('D0CF11E0A1B11AE1')
            )

        elif extension == '.docx':
            try:
                with zipfile.ZipFile(uploaded_file) as archive:
                    valid = (
                        '[Content_Types].xml' in archive.namelist()
                        and 'word/document.xml' in archive.namelist()
                    )
            except (zipfile.BadZipFile, OSError):
                valid = False

        elif extension == '.txt':
            try:
                sample = uploaded_file.read(4096)
                sample.decode('utf-8')
                valid = b'\x00' not in sample
            except UnicodeDecodeError:
                valid = False

        else:
            valid = False

        uploaded_file.seek(0)

        if not valid:
            raise forms.ValidationError(
                'The uploaded file content does not match its file type.'
            )

        return uploaded_file
