# TrustVault – Security Threat Model

## 1. Introduction

TrustVault is a secure document management and sharing application. This threat model identifies potential security risks associated with document storage, user authentication, sharing and access management.

## 2. Identified Threats and Mitigations

### 2.1 Unauthorized Document Access

**Threat:** An unauthorized user may attempt to access another user's private documents.

**Mitigation:**
- Django authentication protects document operations.
- Document ownership is checked on the server.
- Shared access requires an active permission record.

### 2.2 Unauthorized Downloads

**Threat:** A recipient with viewing permission may attempt to download a document.

**Mitigation:**
- Separate preview and download endpoints.
- Server-side DOWNLOAD permission validation.
- Unauthorized download requests are rejected.

### 2.3 Unauthorized Document Sharing

**Threat:** A user may attempt to share documents they do not own.

**Mitigation:**
- The sharing view restricts document selection to its owner.

### 2.4 Access Revocation Failure

**Threat:** A recipient may continue accessing a document after permission has been revoked.

**Mitigation:**
- Active sharing records are checked during document access.
- Revocation updates the permission record.
- Revoked permissions are excluded from active sharing queries.

### 2.5 Malicious File Uploads

**Threat:** An attacker may upload files with misleading extensions or excessively large files.

**Mitigation:**
- Allowed file extensions are restricted.
- Upload size is limited to 10 MB.
- File signatures and selected file structures are validated.

**Limitation:** Comprehensive malware scanning is not currently implemented.

### 2.6 Audit Log Tampering

**Threat:** An attacker may modify recorded security events.

**Mitigation:**
- SHA-256 hashes are generated for audit events.
- Each event references the previous event hash.
- A verification function checks the chain for modifications.

**Limitation:** Database-level attackers may rewrite the complete chain. External tamper-resistant audit storage is a future enhancement.

### 2.7 Cross-Site Request Forgery

**Threat:** An attacker may attempt to trigger unauthorized actions through authenticated users.

**Mitigation:**
- Django CSRF protection is used in POST forms.
- Sensitive operations use POST requests where implemented.

### 2.8 Document Information Leakage

**Threat:** Sensitive document information may be exposed through browser caching or predictable filenames.

**Mitigation:**
- UUID-based document filenames.
- Private, no-store response headers on document delivery.

## 3. Security Limitations

The current implementation does not include:
- Dedicated malware scanning.
- External immutable audit storage.
- Production-grade cloud storage.
- Comprehensive automated penetration testing.

## 4. Conclusion

TrustVault implements authentication, ownership validation, permission-based sharing, access revocation, upload validation and hash-linked audit logging to reduce common document management security risks.