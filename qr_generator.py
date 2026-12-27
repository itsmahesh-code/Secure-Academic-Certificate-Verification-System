
import qrcode
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
QR_FOLDER = BASE_DIR / "qrcode"

QR_FOLDER.mkdir(parents=True, exist_ok=True)


def generate_certificate_qr(certificate_id):

    verification_url = (
       f"http://10.209.106.6:5000/verify/{certificate_id}"
    )

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )

    qr.add_data(verification_url)
    qr.make(fit=True)

    qr_image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    qr_filename = f"{certificate_id}.png"
    qr_path = QR_FOLDER / qr_filename

    qr_image.save(qr_path)

    return str(qr_path.relative_to(BASE_DIR))


if __name__ == "__main__":
    print("QR Generator module is ready.")
