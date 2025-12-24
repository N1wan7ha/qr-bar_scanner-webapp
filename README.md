# QR + Barcode Webapp

Small local webapp that uses your existing `qrscannerad.read_codes()` to decode QR codes and 1D barcodes from uploaded images.

## Prerequisites

- Python 3.10+ recommended
- A working camera/GUI is not required (this decodes uploaded images)
- OS dependency for `pyzbar` (ZBar): see OS notes below

## Run (Windows)

From the workspace root:

1) Install dependencies:

```powershell
python -m pip install -r .\requirements.txt
```

2) Start the server:

```powershell
python .\app.py
```

Or (recommended) use the included run scripts:

```powershell
./script/run.ps1
```

Or:

```bat
script\run.bat
```

3) Open:

- http://127.0.0.1:5000

Important: don’t open `templates/index.html` directly (or via VS Code Live Server on port 5501).
That will cause `/static/app.js` and `/api/decode` to 404 because only the Flask server provides them.

## Run (macOS / Linux)

From the workspace root:

1) Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2) Install dependencies:

```bash
python -m pip install -U pip
python -m pip install -r requirements.txt
```

3) Start the server:

```bash
python app.py
```

Or (recommended) use the included run script:

```bash
chmod +x ./script/run.sh
./script/run.sh
```

4) Open:

- http://127.0.0.1:5000

Important: don’t open `templates/index.html` directly. Always open the URL served by Flask.

## Notes

- If `pyzbar` errors about `zbar`, install ZBar for your OS:
	- Windows: install the ZBar runtime and ensure it’s on your PATH.
	- macOS (Homebrew):
		```bash
		brew install zbar
		```
	- Debian/Ubuntu:
		```bash
		sudo apt-get update
		sudo apt-get install -y libzbar0
		```
- If you see OpenCV-related import errors, reinstall `opencv-python` in your venv and ensure you’re using the same interpreter you installed into.
- PDFs are not supported for upload directly; convert PDF pages to PNG/JPG first.
