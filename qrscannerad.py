import cv2
import os
from pyzbar.pyzbar import decode
import numpy as np

def _safe_decode_bytes(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except Exception:
        return data.decode("utf-8", errors="replace")


def _decode_pyzbar(image) -> list[dict]:
    results: list[dict] = []
    for obj in decode(image):
        raw = obj.data
        if not raw:
            continue
        results.append(
            {
                "type": getattr(obj, "type", "UNKNOWN"),
                "data": _safe_decode_bytes(raw),
            }
        )
    return results


def read_codes(image_path: str, *, try_rotations: bool = True) -> list[dict]:
    """Read QR codes and 1D barcodes from an image.

    Returns a list of dicts like: {"type": "QRCODE"|"CODE128"|..., "data": "..."}
    """
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Could not load image at {image_path}")
        return []

    found: list[dict] = []
    seen: set[tuple[str, str]] = set()

    def add_results(results: list[dict]):
        for r in results:
            key = (r.get("type", "UNKNOWN"), r.get("data", ""))
            if not key[1] or key in seen:
                continue
            seen.add(key)
            found.append(r)

    # Fast path: OpenCV QRCodeDetector (QR-only)
    detector = cv2.QRCodeDetector()
    data, _, _ = detector.detectAndDecode(img)
    if data:
        add_results([{"type": "QRCODE", "data": data}])

    # pyzbar on original image (QR + barcodes)
    add_results(_decode_pyzbar(img))

    # Preprocessing: grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    add_results(_decode_pyzbar(gray))

    # Preprocessing: adaptive threshold
    thresh = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )
    add_results(_decode_pyzbar(thresh))

    # Upscaling (helps small symbols)
    scale_percent = 200
    width = int(img.shape[1] * scale_percent / 100)
    height = int(img.shape[0] * scale_percent / 100)
    if width > 0 and height > 0:
        resized = cv2.resize(img, (width, height), interpolation=cv2.INTER_CUBIC)
        add_results(_decode_pyzbar(resized))

    # Sharpening
    kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
    sharpened = cv2.filter2D(gray, -1, kernel)
    add_results(_decode_pyzbar(sharpened))

    # Padding (quiet zone) + stronger upscaling
    # Many screenshots/crops remove the required white border around a QR code.
    if not found:
        pad = max(20, int(min(img.shape[:2]) * 0.25))
        padded = cv2.copyMakeBorder(
            gray, pad, pad, pad, pad, borderType=cv2.BORDER_CONSTANT, value=255
        )
        add_results(_decode_pyzbar(padded))
        padded_thresh = cv2.adaptiveThreshold(
            padded, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        add_results(_decode_pyzbar(padded_thresh))
        scale_percent2 = 400
        width2 = int(padded.shape[1] * scale_percent2 / 100)
        height2 = int(padded.shape[0] * scale_percent2 / 100)
        if width2 > 0 and height2 > 0:
            padded_big = cv2.resize(
                padded, (width2, height2), interpolation=cv2.INTER_CUBIC
            )
            add_results(_decode_pyzbar(padded_big))

    # Rotation sweep
    if try_rotations and not found:
        (h, w) = img.shape[:2]
        center = (w // 2, h // 2)
        for angle in range(15, 360, 15):
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(img, M, (w, h))
            add_results(_decode_pyzbar(rotated))
            if found:
                break

    return found


def read_qr_code(image_path: str):
    """Backward-compatible helper: returns the first decoded payload string (QR or barcode)."""
    results = read_codes(image_path)
    if not results:
        print("No QR code or barcode found.")
        return None

    first = results[0]
    print(f"Decoded Data ({first['type']}): {first['data']}")
    return first["data"]

# Usage
if __name__ == "__main__":
    # Define the path to the images folder
    # Assuming 'images' folder is in the same directory as this script
    images_dir = os.path.join(os.path.dirname(__file__), "images")
    
    if os.path.exists(images_dir):
        print(f"Scanning images in: {images_dir}")
        files = os.listdir(images_dir)
        if not files:
            print("No files found in the images directory.")
        
        for filename in files:
            # Check for common image extensions
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff')):
                image_path = os.path.join(images_dir, filename)
                print(f"\nScanning: {filename}")
                results = read_codes(image_path)
                if not results:
                    print("No QR code or barcode found.")
                else:
                    for r in results:
                        print(f"Found ({r['type']}): {r['data']}")
    else:
        print(f"Directory not found: {images_dir}")
