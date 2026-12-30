# Drishti AI 2.0 build log (for the final PDF)

## Version 1
One `app.py` with a Streamlit form, Gemini text evaluation, Pydantic validation, EXIF report and SQLite.

## Phase 0: safety net (30 Dec 2026)
- Added `backup_db.py`, `.env.example` and `test_gemini_image.py`; pinned dependencies.
- Stopped Git from tracking databases.
- Live image test: Gemini returned 503 (high demand). **Still to be passed.**
- Interview point: AI services can be temporarily unavailable.

## Phase 1: restructure (30 Dec 2026)
- `app.py`: startup only
- `config.py`: paths, model, API key
- `models.py`: Pydantic model
- `database/db.py`: SQLite
- `services/ai_evaluator.py`: prompt and Gemini call
- `services/image_processor.py`: EXIF
- `components/applicant_form.py`: screen
- Removed unused `score.py`.
- No change in behaviour intended.
- Interview point: each file has one job, so parts can be changed and tested separately.
