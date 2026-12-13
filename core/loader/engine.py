import hashlib
from pathlib import Path

class LoaderEngine:

    @staticmethod
    def file_info(filename):
        path = Path(filename)

        if not path.is_file():
            raise FileNotFoundError(filename)

        data = path.read_bytes()

        return {
            "filename": path.name,
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest()
        }

    @staticmethod
    def compare(first, second):
        a = Path(first).read_bytes()
        b = Path(second).read_bytes()

        return {
            "same": a == b,
            "size_a": len(a),
            "size_b": len(b),
            "sha256_a": hashlib.sha256(a).hexdigest(),
            "sha256_b": hashlib.sha256(b).hexdigest()
        }
