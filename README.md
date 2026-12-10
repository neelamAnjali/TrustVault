# TrustVault – Secure Document Management System

## 1. Project Overview

TrustVault is a secure document management and sharing web application developed using Python and Django.

It enables authenticated users to upload, manage, preview, download and securely share documents with other registered users through permission-based access control.

## 2. Key Features

- User registration and authentication
- Secure document uploads
- Individual document ownership
- Document preview and download
- Permission-based document sharing
- VIEW and DOWNLOAD permissions
- Document access revocation
- Shared With Me dashboard
- Security audit logging
- SHA-256 hash-linked audit verification
- Document deletion
- File extension, size and content validation

## 3. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| Framework | Django |
| Database | SQLite (current local configuration; verify before deployment) |
| Frontend | HTML |
| Authentication | Django Authentication |
| Security | SHA-256 |
| Development Tool | Visual Studio Code |

## 4. Project Structure

- `accounts/` – User registration and authentication
- `config/` – Django project configuration
- `documents/` – Document management and sharing
- `private_media/` – Private uploaded documents
- `manage.py` – Django management utility
- `requirements.txt` – Project dependencies

## 5. Security Features

- Login-protected application views
- Document ownership verification
- Server-side permission enforcement
- Separate preview and download operations
- Access revocation
- CSRF protection
- Private response caching controls
- UUID-based document filenames
- File size and content validation
- SHA-256 hash-linked audit records

## 6. Installation and Setup

1. Clone the repository.
2. Create a Python virtual environment.
3. Install dependencies using `pip install -r requirements.txt`.
4. Configure environment variables.
5. Run database migrations using `python manage.py migrate`.
6. Create an administrator using `python manage.py createsuperuser`.
7. Start the server using `python manage.py runserver`.

## 7. Running the Application

Open the browser and navigate to:

`http://127.0.0.1:8000/`

## 8. Future Enhancements

- Malware scanning
- Production cloud storage
- Enhanced audit-log protection
- Automated security testing
- Production deployment

## 9. Project

**Name:** TrustVault

**Organization:** Snovasys Challenge Project