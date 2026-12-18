# Shree Shankhapala Subrahmanya Temple — Seva Receipt System

Beginner-friendly Flask + SQLite starter project.

## Included
- New receipt page with multiple seva lines and quantity controls
- 42 configured rows from the supplied list (Karthika Pooja Small/Big and Sthala Kaanike Homa/regular are separate)
- Automatic receipt number, date, time, and total
- Cash, UPI, and Card payment modes
- Receipt history and print view
- Two receipt copies displayed side-by-side for continuous-form paper
- No devotee name or mobile number fields

## Run on Windows
1. Install Python 3.10+ from python.org and enable "Add Python to PATH".
2. Extract this ZIP.
3. Open the `temple_seva_system_v2` folder in VS Code.
4. Open Terminal in VS Code and run:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

5. Open `http://127.0.0.1:5000` in your browser.

## Important before real temple use
- Verify every seva name and rate with temple staff.
- The Kannada heading is set to the wording supplied by the user: ಕರ್ನಾಟಕ ಸರ್ಕಾರ / ಹಿಂದೂ ಧಾರ್ಮಿಕ ಸಂಸ್ಥೆಗಳು ಮತ್ತು ಧರ್ಮದಾಯ ದತ್ತಿಗಳ ಇಲಾಖೆ. Verify the official wording and whether the temple is authorized to display the government/department header before using it on official receipts.
- The receipt number currently uses a software-generated `C 000001` series. Set the correct starting number/prefix with temple staff before live use.
- Print CSS is a starting point, not a final calibration. The exact continuous-paper width, page length, perforation positions, tractor margins, and duplicate layout must be calibrated against the actual stationery and printer.
- This starter does not include user accounts, audit logs, void/refund handling, automated backups, or production security. Do not expose the development server to the public internet. Back up `temple_seva.db`.
- This project is a local learning prototype, not a certified accounting system.
