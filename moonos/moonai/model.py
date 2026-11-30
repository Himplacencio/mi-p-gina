"""Explicit, checksum-verified installation of the default MoonAI model."""
import hashlib
import os
from pathlib import Path
import tempfile
from urllib.request import urlopen

NAME = "qwen2.5-1.5b-instruct-q4_k_m.gguf"
URL = "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/dd26da4/" + NAME
SHA256 = "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
MAX_BYTES = 1300000000

def model_path():
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "moonai/models" / NAME

def install():
    target = model_path()
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    digest = hashlib.sha256()
    count = 0
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as out:
            temp = Path(out.name)
            with urlopen(URL, timeout=60) as response:
                while chunk := response.read(1024 * 1024):
                    count += len(chunk)
                    if count > MAX_BYTES:
                        raise ValueError("Descarga demasiado grande")
                    digest.update(chunk)
                    out.write(chunk)
            if digest.hexdigest() != SHA256:
                raise ValueError("SHA256 incorrecto; modelo rechazado")
            out.flush()
            os.fsync(out.fileno())
        os.replace(temp, target)
        return target
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)

if __name__ == "__main__":
    print("Modelo Qwen2.5 1.5B, licencia Apache-2.0, descarga aproximada: 1.12 GB")
    if input("¿Descargar modelo? [s/N] ").strip().lower() == "s":
        print(install())
