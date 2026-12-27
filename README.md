# Secure Academic Certificate Verification System

## Project Overview

The Secure Academic Certificate Verification System is a web-based application developed using Python Flask, SQLite, QR Code technology, and SHA-256 hashing.

The system helps educational institutions register, manage, and verify academic certificates. It uses QR codes for quick verification and a blockchain-inspired ledger to maintain certificate record integrity.

## Objectives

- To provide secure academic certificate verification.
- To prevent certificate forgery and unauthorized modifications.
- To generate unique QR codes for registered certificates.
- To verify certificate authenticity using SHA-256 hashing.
- To maintain verification history.
- To provide an admin dashboard for certificate management.

## Technologies Used

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **Database:** SQLite
- **Security:** SHA-256, Werkzeug password hashing
- **QR Code:** Python qrcode and Pillow

## Main Features

1. Admin Login and Authentication
2. Certificate Registration
3. SHA-256 Hash Generation
4. Blockchain-Inspired Ledger
5. QR Code Generation
6. Student Certificate Access
7. Public Certificate Verification
8. PDF Tampering Detection
9. Certificate Revocation and Restoration
10. Admin Dashboard and Statistics
11. Verification History
12. CSV Export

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
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
├── static/
├── uploads/
├── qrcode/
├── certificates/
├── instance/
└── tests/
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/itsmahesh-code/Secure-Academic-Certificate-Verification-System
```

### 2. Open the Project Folder

```bash
cd Certificate_Verification_System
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

Run the blockchain integrity test:

```bash
python tests/test_blockchain.py
```

Other testing scripts are available in the `tests/` folder.

## Security Approach

- SHA-256 hashing is used to identify certificate file modifications