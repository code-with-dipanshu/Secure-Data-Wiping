# desktop_app/secure_wipe.py
import os
import stat

def _overwrite_file(path, passes=2):
    """
    Overwrite file bytes with random data then truncate.
    Demo-level. Not a certified secure erase.
    """
    try:
        length = os.path.getsize(path)
        with open(path, "r+b", buffering=0) as f:
            for _ in range(passes):
                f.seek(0)
                f.write(os.urandom(length))
                f.flush()
        # final truncate
        with open(path, "r+b", buffering=0) as f:
            f.truncate(0)
    except Exception:
        # try simple write
        try:
            with open(path, "wb") as f:
                f.write(os.urandom(1024))
        except Exception:
            pass

def secure_delete_path(path, passes=2):
    """
    If file: overwrite then remove.
    If dir: walk and remove files then dirs.
    WARNING: destructive. Use only on test files!!!
    """
    if os.path.isfile(path):
        try:
            # ensure writable
            os.chmod(path, stat.S_IWRITE)
        except Exception:
            pass
        _overwrite_file(path, passes=passes)
        try:
            os.remove(path)
        except Exception:
            pass
    elif os.path.isdir(path):
        for root, dirs, files in os.walk(path, topdown=False):
            for name in files:
                fp = os.path.join(root, name)
                try:
                    os.chmod(fp, stat.S_IWRITE)
                except Exception:
                    pass
                _overwrite_file(fp, passes=passes)
                try:
                    os.remove(fp)
                except Exception:
                    pass
            for name in dirs:
                d = os.path.join(root, name)
                try:
                    os.rmdir(d)
                except Exception:
                    pass
        try:
            os.rmdir(path)
        except Exception:
            pass
    else:
        # nothing to do
        raise FileNotFoundError(f"Path not found: {path}")