# Secure Academic Certificate Verification System

## Project Overview

The **Secure Academic Certificate Verification System** is a web-based application developed using Python Flask, SQLite, QR Code technology, and SHA-256 hashing.

The system helps educational institutions securely register, manage, and verify academic certificates. It provides QR-based public verification, PDF integrity checking, and an employer verification facility.

A blockchain-inspired linked ledger is used to maintain certificate record integrity and support verification auditing.

## Objectives

- To provide secure academic certificate verification.
- To detect certificate forgery and unauthorized modifications.
- To generate unique QR codes for registered certificates.
- To verify certificate integrity using SHA-256 hashing.
- To allow employers and HR personnel to verify certificate PDFs.
- To maintain verification history and audit records.
- To provide an administrator dashboard for certificate management.

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| Security | SHA-256, Werkzeug Password Hashing |
| QR Code | Python qrcode, Pillow |
| Version Control | Git, GitHub |
| IDE | Visual Studio Code |

## Main Features

1. Admin Login and Authentication
2. Certificate Registration
3. SHA-256 Hash Generation
4. Blockchain-Inspired Ledger
5. QR Code Generation
6. Student Certificate Access
7. Public Certificate Verification
8. PDF Tampering Detection
9. Employer / HR PDF Verification
10. Certificate Revocation and Restoration
11. Admin Dashboard and Statistics
12. Verification History
13. CSV Export

## Employer / HR PDF Verification

The system provides an additional verification facility for employers and HR personnel.

### Verification Workflow

1. The student shares the certificate PDF and its QR code with the employer.
2. The employer scans the QR code using a smartphone.
3. The public certificate verification page opens.
4. The employer uploads the received certificate PDF.
5. The system generates the SHA-256 hash of the uploaded PDF.
6. The uploaded PDF hash is compared with the original registered certificate hash associated with that Certificate ID.
7. The system displays the verification result.

### Verification Results

- **Verified:** The uploaded PDF matches the original registered certificate.
- **Mismatch:** The uploaded PDF is different or modified.
- **Revoked:** Verification is denied if the certificate has been revoked.
- **Original File Error:** Verification is denied if the original server-side PDF is missing or modified.

The uploaded employer PDF is temporarily used for verification and is not permanently stored.

## Project Structure

```text
Certificate_Verification_System/
│
├── app.py
├── database.py
├── blockchain.py
├── hash_generator.py
├── qr_generator.py
├── create_admin.py
├── check_certificate.py
├── check_verification_logs.py
├── find_register_number.py
├── regenerate_qr.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── admin_dashboard.html
│   ├── admin_login.html
│   ├── admin_verification_history.html
│   ├── public_verification.html
│   ├── student_access.html
│   └── other templates
│
├── static/
│   ├── css/
│   ├── images/
│   └── js/
│
├── uploads/
├── qrcode/
├── instance/
│   └── certificates.db
│
└── tests/
    ├── test_blockchain.py
    ├── test_pdf_tampering.py
    └── test_tampering.py
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/itsmahesh-code/Secure-Academic-Certificate-Verification-System.git
```

### 2. Open the Project Folder

```bash
cd Secure-Academic-Certificate-Verification-System
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the Admin Account

```bash
python create_admin.py
```

### 5. Run the Application

```bash
python app.py
```

### 6. Open in Browser

```text
http://127.0.0.1:5000
```

## Testing

The project includes testing scripts for checking certificate integrity and ledger functionality.

### Blockchain Integrity Test

```bash
python tests/test_blockchain.py
```

### PDF Tampering Test

```bash
python tests/test_pdf_tampering.py
```

### Additional Tampering Test

```bash
python tests/test_tampering.py
```

## Security Approach

- SHA-256 hashing is used to identify certificate file modifications.
- Admin passwords are protected using Werkzeug password hashing.
- Unique Certificate IDs identify registered certificates.
- QR codes provide access to public certificate verification.
- Original certificate files are checked for integrity.
- Employer-uploaded PDFs are compared against the original certificate hash.
- Revoked certificates are denied verification.
- Verification attempts are recorded in the verification history.
- Temporary employer-uploaded PDF files are deleted after verification.

**Note:** The current implementation uses a SQLite-based blockchain-inspired ledger. It is not a decentralized production blockchain and does not independently guarantee complete tamper-proof security.

## Future Enhancements

- Integration with a production blockchain network.
- Digital signature-based certificate authentication.
- Cloud deployment with secure backup.
- Mobile application for certificate verification.
- Institutional API integration.
- Advanced verification analytics.

## Conclusion

The Secure Academic Certificate Verification System provides a practical approach to academic certificate authentication.

By combining QR Code technology, SHA-256 hashing, SQLite database management, and a blockchain-inspired ledger, the system helps detect modified certificates and simplifies verification.

The additional Employer / HR PDF Verification feature allows external organizations to upload and compare certificate PDFs against their original registered records.

This project demonstrates the practical application of cybersecurity concepts in protecting academic credentials and improving trust in digital certificate verification.

## Developer

**Mahesh N**  
B.E. Computer Science and Engineering (Cyber Security)  
Sethu Institute of Technology

GitHub: https://github.com/itsmahesh-code

**Repository:**  
https://github.com/itsmahesh-code/Secure-Academic-Certificate-Verification-System
