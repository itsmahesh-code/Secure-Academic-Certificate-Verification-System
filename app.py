
import os
import uuid
import csv
import io
import tempfile

from pathlib import Path

from flask import (
    Flask,
    Response,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    send_from_directory
)

from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

from database import get_db_connection
from hash_generator import generate_file_hash
from blockchain import add_block
from qr_generator import generate_certificate_qr


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = BASE_DIR / "uploads"

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "development-secret-key-change-before-deployment"
)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)


# ==========================================
# ADMIN LOGIN
# ==========================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        connection = get_db_connection()

        try:
            admin = connection.execute(
                "SELECT * FROM admins WHERE username = ?",
                (username,)
            ).fetchone()

        finally:
            connection.close()

        if admin and check_password_hash(
            admin["password_hash"], password
        ):

            session.clear()
            session["admin_id"] = admin["id"]
            session["admin_username"] = admin["username"]

            flash("Login successful!", "success")

            return redirect(url_for("admin_dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("admin_login.html")


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@app.route("/admin/dashboard")
def admin_dashboard():

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:

        certificates = connection.execute("""
            SELECT
                certificate_id,
                student_name,
                register_number,
                department,
                institution_name,
                course_name,
                certificate_name,
                issue_date,
                created_at,
                status
            FROM certificates
            ORDER BY created_at DESC
        """).fetchall()

        total_certificates = connection.execute(
            "SELECT COUNT(*) FROM certificates"
        ).fetchone()[0]

        active_certificates = connection.execute(
            """
            SELECT COUNT(*)
            FROM certificates
            WHERE status = 'active'
            """
        ).fetchone()[0]

        revoked_certificates = connection.execute(
            """
            SELECT COUNT(*)
            FROM certificates
            WHERE status = 'revoked'
            """
        ).fetchone()[0]

        # Verification statistics

        total_verifications = connection.execute(
            "SELECT COUNT(*) FROM verification_logs"
        ).fetchone()[0]

        successful_verifications = connection.execute(
            """
            SELECT COUNT(*)
            FROM verification_logs
            WHERE outcome = 'verified'
            """
        ).fetchone()[0]

        failed_verifications = connection.execute(
            """
            SELECT COUNT(*)
            FROM verification_logs
            WHERE outcome IN (
                'revoked',
                'tampered',
                'file_missing'
            )
            """
        ).fetchone()[0]

    finally:
        connection.close()

    return render_template(
        "admin_dashboard.html",
        certificates=certificates,
        total_certificates=total_certificates,
        active_certificates=active_certificates,
        revoked_certificates=revoked_certificates,
        total_verifications=total_verifications,
        successful_verifications=successful_verifications,
        failed_verifications=failed_verifications
    )


# ==========================================
# ADMIN VERIFICATION HISTORY
# ==========================================

@app.route("/admin/verification-history")
def admin_verification_history():

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:

        # Retrieve verification history

        logs = connection.execute("""
            SELECT
                verification_logs.id,
                verification_logs.certificate_id,
                verification_logs.verification_time,
                verification_logs.outcome,
                verification_logs.method,
                certificates.student_name
            FROM verification_logs
            LEFT JOIN certificates
            ON verification_logs.certificate_id =
               certificates.certificate_id
            ORDER BY verification_logs.id DESC
        """).fetchall()

        # Total verification attempts

        total_verifications = connection.execute(
            "SELECT COUNT(*) FROM verification_logs"
        ).fetchone()[0]

        # Successful verifications

        successful_verifications = connection.execute(
            """
            SELECT COUNT(*)
            FROM verification_logs
            WHERE outcome = 'verified'
            """
        ).fetchone()[0]

        # Failed verifications

        failed_verifications = connection.execute(
            """
            SELECT COUNT(*)
            FROM verification_logs
            WHERE outcome IN (
                'revoked',
                'tampered',
                'file_missing'
            )
            """
        ).fetchone()[0]

    finally:
        connection.close()

    return render_template(
        "admin_verification_history.html",
        logs=logs,
        total_verifications=total_verifications,
        successful_verifications=successful_verifications,
        failed_verifications=failed_verifications
    )


# ==========================================
# ADMIN EXPORT CERTIFICATES TO CSV
# ==========================================

@app.route("/admin/export-certificates")
def admin_export_certificates():

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:

        certificates = connection.execute(
            """
            SELECT
                certificate_id,
                student_name,
                register_number,
                department,
                institution_name,
                course_name,
                certificate_name,
                issue_date,
                certificate_hash,
                status,
                created_at
            FROM certificates
            ORDER BY created_at DESC
            """
        ).fetchall()

    finally:
        connection.close()

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Certificate ID",
        "Student Name",
        "Register Number",
        "Department",
        "Institution Name",
        "Course Name",
        "Certificate Name",
        "Issue Date",
        "SHA-256 Hash",
        "Status",
        "Created At"
    ])

    for certificate in certificates:

        writer.writerow([
            certificate["certificate_id"],
            certificate["student_name"],
            certificate["register_number"],
            certificate["department"],
            certificate["institution_name"],
            certificate["course_name"],
            certificate["certificate_name"],
            certificate["issue_date"],
            certificate["certificate_hash"],
            certificate["status"],
            certificate["created_at"]
        ])

    csv_data = "\ufeff" + output.getvalue()

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=certificate_records.csv"
        }
    )


# ==========================================
# ADMIN EXPORT VERIFICATION HISTORY TO CSV
# ==========================================

@app.route("/admin/export-verification-history")
def admin_export_verification_history():

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:

        logs = connection.execute("""
            SELECT
                verification_logs.id,
                verification_logs.certificate_id,
                certificates.student_name,
                verification_logs.verification_time,
                verification_logs.outcome,
                verification_logs.method
            FROM verification_logs
            LEFT JOIN certificates
            ON verification_logs.certificate_id =
               certificates.certificate_id
            ORDER BY verification_logs.id DESC
        """).fetchall()

    finally:
        connection.close()

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Log ID",
        "Certificate ID",
        "Student Name",
        "Verification Time",
        "Outcome",
        "Method"
    ])

    for log in logs:

        writer.writerow([
            log["id"],
            log["certificate_id"],
            log["student_name"] or "N/A",
            log["verification_time"],
            log["outcome"],
            log["method"]
        ])

    csv_data = "\ufeff" + output.getvalue()

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=verification_history.csv"
        }
    )


# ==========================================
# CERTIFICATE REGISTRATION
# ==========================================

@app.route("/admin/register-certificate", methods=["GET", "POST"])
def register_certificate():

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    if request.method == "POST":

        student_name = request.form.get(
            "student_name", ""
        ).strip()

        register_number = request.form.get(
            "register_number", ""
        ).strip()

        department = request.form.get(
            "department", ""
        ).strip()

        institution_name = request.form.get(
            "institution_name", ""
        ).strip()

        course_name = request.form.get(
            "course_name", ""
        ).strip()

        certificate_name = request.form.get(
            "certificate_name", ""
        ).strip()

        issue_date = request.form.get(
            "issue_date", ""
        ).strip()

        certificate_file = request.files.get("certificate_file")

        if not all([
            student_name,
            register_number,
            department,
            institution_name,
            course_name,
            certificate_name,
            issue_date
        ]):

            flash(
                "Please fill in all required details.",
                "danger"
            )

            return redirect(url_for("register_certificate"))

        if not certificate_file or not certificate_file.filename:

            flash(
                "Please select a certificate PDF.",
                "danger"
            )

            return redirect(url_for("register_certificate"))

        original_filename = secure_filename(
            certificate_file.filename
        )

        if not original_filename.lower().endswith(".pdf"):

            flash(
                "Only PDF files are allowed.",
                "danger"
            )

            return redirect(url_for("register_certificate"))

        # Validate PDF signature

        pdf_header = certificate_file.stream.read(5)
        certificate_file.stream.seek(0)

        if pdf_header != b"%PDF-":

            flash("Invalid PDF file.", "danger")

            return redirect(url_for("register_certificate"))

        # Generate certificate ID

        certificate_id = (
            "CERT-" + uuid.uuid4().hex[:12].upper()
        )

        saved_filename = certificate_id + ".pdf"
        file_path = UPLOAD_FOLDER / saved_filename

        try:

            # Save PDF

            certificate_file.save(str(file_path))

            # Generate SHA-256 hash

            certificate_hash = generate_file_hash(file_path)

            connection = get_db_connection()

            try:

                connection.execute(
                    """
                    INSERT INTO certificates (
                        certificate_id,
                        student_name,
                        register_number,
                        department,
                        institution_name,
                        course_name,
                        certificate_name,
                        issue_date,
                        file_path,
                        certificate_hash
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        certificate_id,
                        student_name,
                        register_number,
                        department,
                        institution_name,
                        course_name,
                        certificate_name,
                        issue_date,
                        str(file_path.relative_to(BASE_DIR)),
                        certificate_hash
                    )
                )

                connection.commit()

            finally:
                connection.close()

            # Generate QR code

            qr_path = generate_certificate_qr(certificate_id)

            print("QR Code generated:", qr_path)

            # Add to blockchain-inspired ledger

            add_block(certificate_id)

            flash(
                f"Certificate registered successfully! ID: {certificate_id}",
                "success"
            )

            return redirect(url_for("admin_dashboard"))

        except Exception:

            if file_path.exists():
                file_path.unlink()

            connection = get_db_connection()

            try:

                connection.execute(
                    """
                    DELETE FROM certificates
                    WHERE certificate_id = ?
                    """,
                    (certificate_id,)
                )

                connection.commit()

            finally:
                connection.close()

            qr_file = BASE_DIR / "qrcode" / f"{certificate_id}.png"

            if qr_file.exists():
                qr_file.unlink()

            app.logger.exception(
                "Certificate registration failed."
            )

            flash(
                "Certificate registration failed. Please check the details and try again.",
                "danger"
            )

            return redirect(url_for("register_certificate"))

    return render_template("certificate_upload.html")


# ==========================================
# STUDENT CERTIFICATE ACCESS
# ==========================================

@app.route("/student/access", methods=["GET", "POST"])
def student_access():

    if request.method == "POST":

        certificate_id = request.form.get(
            "certificate_id", ""
        ).strip().upper()

        register_number = request.form.get(
            "register_number", ""
        ).strip()

        if not certificate_id or not register_number:

            flash(
                "Please enter both Certificate ID and Register Number.",
                "danger"
            )

            return redirect(url_for("student_access"))

        connection = get_db_connection()

        try:

            certificate = connection.execute(
                """
                SELECT
                    certificate_id,
                    student_name,
                    register_number,
                    department,
                    institution_name,
                    course_name,
                    certificate_name,
                    issue_date
                FROM certificates
                WHERE certificate_id = ?
                AND register_number = ?
                AND status = 'active'
                """,
                (certificate_id, register_number)
            ).fetchone()

        finally:
            connection.close()

        if certificate is None:

            flash(
                "Invalid Certificate ID or Register Number, "
                "or certificate is not active.",
                "danger"
            )

            return redirect(url_for("student_access"))

        return render_template(
            "student_certificate.html",
            certificate=certificate
        )

    return render_template("student_access.html")


# ==========================================
# STUDENT CERTIFICATE PDF DOWNLOAD
# ==========================================

@app.route("/student/download/<certificate_id>", methods=["GET"])
def download_certificate(certificate_id):

    register_number = request.args.get(
        "register_number", ""
    ).strip()

    if not register_number:

        flash(
            "Please verify your student details first.",
            "danger"
        )

        return redirect(url_for("student_access"))

    connection = get_db_connection()

    try:

        certificate = connection.execute(
            """
            SELECT file_path
            FROM certificates
            WHERE certificate_id = ?
            AND register_number = ?
            AND status = 'active'
            """,
            (certificate_id, register_number)
        ).fetchone()

    finally:
        connection.close()

    if certificate is None:

        flash("Certificate access denied.", "danger")

        return redirect(url_for("student_access"))

    file_path = (
        BASE_DIR / certificate["file_path"]
    ).resolve()

    try:
        file_path.relative_to(UPLOAD_FOLDER.resolve())

    except ValueError:

        flash(
            "Invalid certificate file location.",
            "danger"
        )

        return redirect(url_for("student_access"))

    if not file_path.is_file():

        flash(
            "Certificate PDF not found.",
            "danger"
        )

        return redirect(url_for("student_access"))

    return send_from_directory(
        str(UPLOAD_FOLDER.resolve()),
        file_path.name,
        as_attachment=True,
        download_name=f"{certificate_id}.pdf"
    )


# ==========================================
# STUDENT QR CODE DOWNLOAD
# ==========================================

@app.route("/student/download-qr/<certificate_id>", methods=["GET"])
def download_qr(certificate_id):

    register_number = request.args.get(
        "register_number", ""
    ).strip()

    if not register_number:

        flash(
            "Please verify your student details first.",
            "danger"
        )

        return redirect(url_for("student_access"))

    connection = get_db_connection()

    try:

        certificate = connection.execute(
            """
            SELECT certificate_id
            FROM certificates
            WHERE certificate_id = ?
            AND register_number = ?
            AND status = 'active'
            """,
            (certificate_id, register_number)
        ).fetchone()

    finally:
        connection.close()

    if certificate is None:

        flash("QR code access denied.", "danger")

        return redirect(url_for("student_access"))

    qr_folder = BASE_DIR / "qrcode"
    qr_file = qr_folder / f"{certificate_id}.png"

    if not qr_file.is_file():

        flash("QR code not found.", "danger")

        return redirect(url_for("student_access"))

    return send_from_directory(
        str(qr_folder.resolve()),
        qr_file.name,
        as_attachment=True,
        download_name=f"{certificate_id}_QR.png"
    )


# ==========================================
# ADMIN DOWNLOAD ORIGINAL CERTIFICATE PDF
# ==========================================

@app.route("/admin/download-certificate/<certificate_id>")
def admin_download_certificate(certificate_id):

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:

        certificate = connection.execute(
            """
            SELECT file_path
            FROM certificates
            WHERE certificate_id = ?
            """,
            (certificate_id,)
        ).fetchone()

    finally:
        connection.close()

    if certificate is None:

        flash("Certificate not found.", "danger")

        return redirect(url_for("admin_dashboard"))

    upload_folder = (BASE_DIR / "uploads").resolve()
    pdf_path = (BASE_DIR / certificate["file_path"]).resolve()

    if upload_folder not in pdf_path.parents:

        flash("Invalid certificate file path.", "danger")

        return redirect(url_for(
            "admin_view_certificate",
            certificate_id=certificate_id
        ))

    if not pdf_path.is_file():

        flash("Certificate PDF file not found.", "danger")

        return redirect(url_for(
            "admin_view_certificate",
            certificate_id=certificate_id
        ))

    return send_from_directory(
        str(upload_folder),
        pdf_path.name,
        as_attachment=True
    )


# ==========================================
# ADMIN VIEW QR CODE
# ==========================================

@app.route("/admin/view-qrcode/<certificate_id>")
def admin_view_qrcode(certificate_id):

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:

        certificate = connection.execute(
            """
            SELECT certificate_id
            FROM certificates
            WHERE certificate_id = ?
            """,
            (certificate_id,)
        ).fetchone()

    finally:
        connection.close()

    if certificate is None:

        flash("Certificate not found.", "danger")

        return redirect(url_for("admin_dashboard"))

    qr_folder = (BASE_DIR / "qrcode").resolve()
    qr_file = qr_folder / f"{certificate_id}.png"

    if not qr_file.is_file():

        flash("QR code file not found.", "danger")

        return redirect(url_for(
            "admin_view_certificate",
            certificate_id=certificate_id
        ))

    return send_from_directory(
        str(qr_folder),
        qr_file.name,
        as_attachment=False
    )


# ==========================================
# ADMIN DOWNLOAD QR CODE
# ==========================================

@app.route("/admin/download-qrcode/<certificate_id>")
def admin_download_qrcode(certificate_id):

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:

        certificate = connection.execute(
            """
            SELECT certificate_id
            FROM certificates
            WHERE certificate_id = ?
            """,
            (certificate_id,)
        ).fetchone()

    finally:
        connection.close()

    if certificate is None:

        flash("Certificate not found.", "danger")

        return redirect(url_for("admin_dashboard"))

    qr_folder = (BASE_DIR / "qrcode").resolve()
    qr_file = qr_folder / f"{certificate_id}.png"

    if not qr_file.is_file():

        flash("QR code file not found.", "danger")

        return redirect(url_for(
            "admin_view_certificate",
            certificate_id=certificate_id
        ))

    return send_from_directory(
        str(qr_folder),
        qr_file.name,
        as_attachment=True,
        download_name=f"{certificate_id}_QR.png"
    )


# ==========================================
# ADMIN REVOKE CERTIFICATE
# ==========================================

@app.route("/admin/revoke-certificate/<certificate_id>", methods=["POST"])
def admin_revoke_certificate(certificate_id):

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:

        certificate = connection.execute(
            """
            SELECT status
            FROM certificates
            WHERE certificate_id = ?
            """,
            (certificate_id,)
        ).fetchone()

        if certificate is None:

            flash("Certificate not found.", "danger")

        elif certificate["status"] == "revoked":

            flash("This certificate is already revoked.", "warning")

        else:

            connection.execute(
                """
                UPDATE certificates
                SET status = 'revoked'
                WHERE certificate_id = ?
                """,
                (certificate_id,)
            )

            connection.commit()

            flash("Certificate revoked successfully.", "success")

    except Exception:

        connection.rollback()

        flash("Unable to revoke certificate.", "danger")

    finally:
        connection.close()

    return redirect(
        url_for(
            "admin_view_certificate",
            certificate_id=certificate_id
        )
    )


# ==========================================
# ADMIN RESTORE CERTIFICATE
# ==========================================

@app.route("/admin/restore-certificate/<certificate_id>", methods=["POST"])
def admin_restore_certificate(certificate_id):

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:

        certificate = connection.execute(
            """
            SELECT status
            FROM certificates
            WHERE certificate_id = ?
            """,
            (certificate_id,)
        ).fetchone()

        if certificate is None:

            flash("Certificate not found.", "danger")

        elif certificate["status"] == "active":

            flash("This certificate is already active.", "warning")

        else:

            connection.execute(
                """
                UPDATE certificates
                SET status = 'active'
                WHERE certificate_id = ?
                """,
                (certificate_id,)
            )

            connection.commit()

            flash("Certificate restored successfully.", "success")

    except Exception:

        connection.rollback()

        flash("Unable to restore certificate.", "danger")

    finally:
        connection.close()

    return redirect(
        url_for(
            "admin_view_certificate",
            certificate_id=certificate_id
        )
    )


# ==========================================
# ADMIN VIEW CERTIFICATE DETAILS
# ==========================================

@app.route("/admin/certificate/<certificate_id>")
def admin_view_certificate(certificate_id):

    if "admin_id" not in session:

        flash("Please login first.", "warning")

        return redirect(url_for("admin_login"))

    connection = get_db_connection()

    try:

        certificate = connection.execute(
            """
            SELECT *
            FROM certificates
            WHERE certificate_id = ?
            """,
            (certificate_id,)
        ).fetchone()

    finally:
        connection.close()

    if certificate is None:

        flash("Certificate not found.", "danger")

        return redirect(url_for("admin_dashboard"))

    return render_template(
        "admin_certificate_details.html",
        certificate=certificate
    )


# ==========================================
# ADMIN LOGOUT
# ==========================================

@app.route("/admin/logout")
def admin_logout():

    session.clear()

    flash(
        "You have been logged out.",
        "success"
    )

    return redirect(url_for("admin_login"))


# ==========================================
# FILE SIZE ERROR HANDLER
# ==========================================

@app.errorhandler(413)
def file_too_large(error):

    flash(
        "File is too large. Maximum size is 10 MB.",
        "danger"
    )

    # If the oversized request came from the employer upload form,
    # return to the same certificate's public verification page.
    if request.endpoint == "verify_uploaded_certificate":
        certificate_id = (request.view_args or {}).get("certificate_id")

        if certificate_id:
            return redirect(
                url_for(
                    "verify_certificate",
                    certificate_id=certificate_id
                )
            )

    return redirect(url_for("register_certificate"))


# ==========================================
# PUBLIC CERTIFICATE VERIFICATION
# ==========================================

@app.route("/verify/<certificate_id>", methods=["GET"])
def verify_certificate(certificate_id):

    connection = get_db_connection()

    try:

        certificate = connection.execute(
            """
            SELECT
                certificate_id,
                student_name,
                register_number,
                department,
                institution_name,
                course_name,
                certificate_name,
                issue_date,
                file_path,
                certificate_hash,
                status
            FROM certificates
            WHERE certificate_id = ?
            """,
            (certificate_id,)
        ).fetchone()

        # Certificate not found

        if certificate is None:

            return render_template(
                "public_verification.html",
                result="not_found",
                certificate=None
            )

        # Certificate revoked

        if certificate["status"] != "active":

            result = "revoked"

        else:

            file_path = (
                BASE_DIR / certificate["file_path"]
            ).resolve()

            try:

                file_path.relative_to(UPLOAD_FOLDER.resolve())

                if not file_path.is_file():

                    result = "file_missing"

                else:

                    current_hash = generate_file_hash(
                        str(file_path)
                    )

                    if current_hash != certificate["certificate_hash"]:

                        result = "tampered"

                    else:

                        result = "verified"

            except ValueError:

                result = "file_missing"

        # Save verification history

        connection.execute(
            """
            INSERT INTO verification_logs (
                certificate_id,
                outcome,
                method
            )
            VALUES (?, ?, ?)
            """,
            (
                certificate_id,
                result,
                "Public URL / QR Code"
            )
        )

        connection.commit()

    except Exception:

        connection.rollback()

        app.logger.exception(
            "Certificate verification failed."
        )

        return "Unable to complete certificate verification.", 500

    finally:
        connection.close()

    return render_template(
        "public_verification.html",
        result=result,
        certificate=certificate
    )




# ==========================================
# EMPLOYER / HR CERTIFICATE PDF VERIFICATION
# ==========================================

@app.route(
    "/verify-upload/<certificate_id>",
    methods=["POST"]
)
def verify_uploaded_certificate(certificate_id):

    connection = get_db_connection()
    temp_path = None

    try:

        # Fetch ONLY the certificate identified by the QR URL.
        certificate = connection.execute(
            """
            SELECT *
            FROM certificates
            WHERE certificate_id = ?
            """,
            (certificate_id,)
        ).fetchone()

        if certificate is None:
            return render_template(
                "public_verification.html",
                result="not_found",
                certificate=None,
                upload_result="not_found"
            )

        # A revoked certificate must never be accepted.
        if certificate["status"] != "active":

            result = "revoked"
            upload_result = "revoked"
            log_outcome = "revoked"

        else:

            # First verify the original PDF stored by the institution.
            original_path = (
                BASE_DIR / certificate["file_path"]
            ).resolve()

            try:
                original_path.relative_to(
                    UPLOAD_FOLDER.resolve()
                )

                if not original_path.is_file():
                    result = "file_missing"

                else:
                    original_hash = generate_file_hash(
                        str(original_path)
                    )

                    if original_hash != certificate["certificate_hash"]:
                        result = "tampered"
                    else:
                        result = "verified"

            except ValueError:
                result = "file_missing"

            upload_result = None
            log_outcome = result

            # Do not compare the HR file if the original is not valid.
            if result == "verified":

                uploaded_file = request.files.get(
                    "certificate_file"
                )

                if (
                    uploaded_file is None
                    or not uploaded_file.filename
                ):
                    upload_result = "invalid_upload"
                    log_outcome = "invalid_upload"

                else:

                    safe_filename = secure_filename(
                        uploaded_file.filename
                    )

                    if not safe_filename.lower().endswith(".pdf"):

                        upload_result = "invalid_upload"
                        log_outcome = "invalid_upload"

                    else:

                        # Check the actual PDF signature, not only its name.
                        pdf_signature = uploaded_file.stream.read(5)
                        uploaded_file.stream.seek(0)

                        if pdf_signature != b"%PDF-":

                            upload_result = "invalid_upload"
                            log_outcome = "invalid_upload"

                        else:

                            # Store the HR upload temporarily only.
                            with tempfile.NamedTemporaryFile(
                                delete=False,
                                suffix=".pdf"
                            ) as temp_file:
                                temp_path = Path(temp_file.name)

                            uploaded_file.save(str(temp_path))

                            uploaded_hash = generate_file_hash(
                                str(temp_path)
                            )

                            # Compare only with the hash for this QR ID.
                            if uploaded_hash == certificate["certificate_hash"]:
                                upload_result = "upload_verified"
                                log_outcome = "verified"
                            else:
                                upload_result = "upload_mismatch"
                                log_outcome = "tampered"

        # Record the employer verification attempt.
        connection.execute(
            """
            INSERT INTO verification_logs (
                certificate_id,
                outcome,
                method
            )
            VALUES (?, ?, ?)
            """,
            (
                certificate_id,
                log_outcome,
                "Employer PDF Upload"
            )
        )

        connection.commit()

        return render_template(
            "public_verification.html",
            result=result,
            certificate=certificate,
            upload_result=upload_result
        )

    except Exception:

        connection.rollback()

        app.logger.exception(
            "Employer PDF verification failed."
        )

        return "Unable to complete verification.", 500

    finally:

        # Delete the temporary HR-uploaded PDF.
        if temp_path is not None:
            try:
                if temp_path.exists():
                    temp_path.unlink()
            except OSError:
                app.logger.exception(
                    "Could not delete temporary employer upload."
                )

        connection.close()


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
