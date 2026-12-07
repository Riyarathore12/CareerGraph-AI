# CareerGraph AI — Day 18
Flask career exploration prototype using user-supplied official O*NET Technology Skills and Occupation Data tab-separated files, PDF resume text, and optional public GitHub repository languages. Download text files from https://www.onetcenter.org/database.html . Scores are exact technology-name overlap, not hiring probabilities. GitHub reads at most 100 recent public repositories; scanned PDFs require OCR outside this app. No authentication; use privately. O*NET data is not bundled. See O*NET licensing at https://www.onetcenter.org/license_db.html .

Run: pip install -r requirements.txt; python -m flask --app app run
