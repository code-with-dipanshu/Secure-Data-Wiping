# desktop_app/ai_analyzer.py
import os

HIGH_EXT = {'.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.pdf', '.pst', '.mdb'}
MED_EXT = {'.csv', '.json', '.jpg', '.jpeg', '.png', '.mp4', '.mov'}

def quick_risk_assess(path):
    """
    Simple heuristic risk assessor (demo).
    Replace with ML model for production.
    """
    try:
        if os.path.isdir(path):
            # if folder, check contained file types
            for root, dirs, files in os.walk(path):
                for f in files[:30]:
                    ext = os.path.splitext(f)[1].lower()
                    if ext in HIGH_EXT:
                        return "High"
                    if ext in MED_EXT:
                        return "Medium"
            return "Low"
        else:
            ext = os.path.splitext(path)[1].lower()
            if ext in HIGH_EXT:
                return "High"
            if ext in MED_EXT:
                return "Medium"
            size = os.path.getsize(path)
            if size > 10 * 1024 * 1024:
                return "Medium"
            return "Low"
    except Exception:
        return "Low"