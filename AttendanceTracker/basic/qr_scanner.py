"""
Scan QR codes using a webcam.

Decodes the QR payload and returns the structured data dict, or
returns a plain string if the payload is not JSON.
"""

import json

import cv2

from pyzbar.pyzbar import decode


def scan_qr():
    """
    Scan a QR code and return its value.

    Returns:
        dict | str | None
    """
    camera = cv2.VideoCapture(0)

    while True:

        success, frame = camera.read()

        if not success:
            break

        decoded = decode(frame)

        for qr in decoded:

            payload = qr.data.decode("utf-8")

            camera.release()
            cv2.destroyAllWindows()

            return parse_payload(payload)

        cv2.imshow("QR Scanner", frame)

        if cv2.waitKey(1) == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()

    return None


def parse_payload(payload):
    """
    Convert a QR payload into a dict when it is JSON, otherwise
    return the raw string.

    Returns:
        dict | str
    """
    try:
        return json.loads(payload)
    except (json.JSONDecodeError, TypeError):
        return payload