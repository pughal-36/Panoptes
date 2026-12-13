# Demo script: Panoptes (about 4 minutes)

Read quoted lines aloud. Actions are in brackets.

## Before you start
- Run the backend (`backend/`) and frontend (`web/`) locally, or open the deployed URL. Confirm sign-in on `/login` works with a seeded demo account (`demo.citizen` or `demo.inspector`, enabled via `PANOPTES_SEED_DEMO_ACCOUNTS=true` in non-production environments; see `backend/app/db/seed.py`) before going on stage.
- Use Chrome DevTools at 375px width for the phone view.
- Check the 5 tracked synthetic presets served from `/presets/` (`GET /api/presets` in `backend/app/routers/rules.py` and `backend/presets/`): `atta_1kg.jpg`, `biscuit_violation.jpg`, `drink_750ml.jpg`, `soap_125g.jpg`, and `earbuds_violation.jpg`.
- Do not open the legacy Streamlit app (`app.py` / `streamlit_app.py`) or `FRONTEND/`. Do not open `backend/reports/Audit_Report_*.pdf` from before the rebuild; those legacy PDFs carry Government of India headers and a Section 63 BSA certification claim that contradicts the screening-only notice.

## 0:00 Opening (20 s)
"Packaged goods must carry specific declarations under the Legal Metrology (Packaged Commodities) Rules, 2011. Inspectors check these by hand. Panoptes gives a first-pass screen of a label photo and flags what fails or needs manual review."

[Show the dashboard at `/dashboard`.]

"It is a screening tool. It does not certify compliance, and I'll show where it stops."

## 0:20 Start a new inspection (30 s)
[Go to `/inspections/new`. Choose a Commodity Category, for example `FOOD`.]

"The category decides which statutory checks apply. Food packs also get the FSSAI license and veg or non-veg markers checked."

[Enter the Principal Display Panel area in cm², state, district, and PIN code.]

"Surface area is typed in by the inspector. The app does not measure it yet."

## 0:50 Upload and validate (20 s)
[Pick a JPG. Then try a PDF to show the rejection.]

"Only JPG, PNG, and WebP up to 10 MB are accepted. The check happens in the browser and again on the server."

## 1:10 Scan (30 s)
[Tap **Run Compliance Inspection**.]

"The image goes to the backend. EasyOCR reads the text, the app looks for symbols like the QR code and the veg dot, and then the rules run on that text."

## 1:40 Read the result (90 s)
[Review the rule breakdown (`RuleBreakdown`) for a non-compliant preset such as `biscuit_violation.jpg` or `earbuds_violation.jpg`.]

"Each card is one rule from the Rules, with its rule number. Red is `FAIL`, green is `PASS`, blue is `EXEMPT`, and amber is `REVIEW REQUIRED`."

[Point at a `FAIL` card, for example `Rule 6(1)(c)` net quantity (`NON_SI_UNIT_GM`) or `Rule 6(1)(e)` MRP (`MRP_NO_TAX_DECLARATION`).]

"The Extracted Evidence line shows the text the OCR matched. An inspector can check that against the pack."

[Scroll to the OCR evidence viewer (`OcrEvidenceViewer`) directly above the rules.]

"Boxes show where each piece of text was read. The confidence of each token is listed. If a reading looks wrong, this is the first place to check."

## 3:10 Borderline and partial-read review (50 s)
[Load a tracked preset such as `atta_1kg.jpg` and enter a larger PDP surface area so measured numeral height falls just below the Rule 7 Table II threshold—or scan a food pack where only one of FSSAI or the veg mark is detected, or only a partial address is visible—so a rule triggers `REVIEW REQUIRED`. (Note: none of the 5 tracked presets in `backend/presets/` is blurred, and completely illegible text marks rules `FAIL` rather than `REVIEW REQUIRED`.)]

"When a measurement is borderline—like numeral height near the Rule 7 Table II threshold—or only part of a declaration is detected, the app marks the rule `REVIEW REQUIRED` instead of guessing a pass."

"This matters more than any single pass or fail. A screening tool that flags borderline cases for human review is safer than one that silently passes."

## 4:00 Close (20 s)
[Click **Open Full Report** to open `/reports/[reportId]` and show **Print Summary** and **Download Forensic PDF**.]

"Each scan saves a case ID, an evidence SHA-256 hash, and a PDF. The gaps are listed in the README under Future scope."

## If something goes wrong
- **Scan is slow:** "The OCR model is running on the server. The first scan after startup is slower." Scan the same file again.
- **A rule gives an odd result:** Do not argue. Say "that's a known weak spot, the rule reads text next to the value." Show the OCR evidence and move on.
- **Known weak spots to mention if asked:** the USP value and country-of-origin text can pick up nearby words, and the PDF does not yet render the `₹` symbol (it renders as a solid box).
- **Legal question:** "I can't give a legal opinion. The rule and sub-rule are shown on each row, and a qualified officer makes that call."

## Questions to expect
- **Does it store images?** Uploads are kept on the server under `PANOPTES_DATA_DIR/uploads/` and served only to the owning user or an inspector. There is no public image gallery.
- **Why server-side OCR?** EasyOCR and OpenCV run in the Python backend, so the browser stays light and the detection code is testable.
- **How many rules?** Ten checks, mapped to Rule 6(1), Rule 6(11), Rule 7 Table II, and the category-specific mandates (`FOOD`/`DRINKS`, `SOAP`/`COSMETICS`, `ELECTRONICS`).
- **Is it a certificate?** No. The report is a screening record for a human decision.
