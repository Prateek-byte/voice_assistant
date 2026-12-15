# Standalone experiments

These prototypes are retained for reference and are not imported by Dobby or included in its package. They are not automated tests.

| Script | Original | Purpose |
| --- | --- | --- |
| `coding_question_capture.py` | `new_exp.py` | Screenshot collection and coding-question extraction using a legacy Gemini SDK |
| `pen_detection.py` | `new_exp2.py` | Camera-based pen counting and Notepad control |
| `gesture_mute.py` | `sample_testing.py` | MediaPipe gesture-based volume experiment |
| `image_text_overlay.py` | `image_change.py` | Local image text overlay |

Hardware loops and image edits are behind main guards. Each experiment may need additional dependencies and path configuration; they are not covered by the application's runtime requirements.
