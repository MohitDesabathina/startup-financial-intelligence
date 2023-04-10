import subprocess,sys,shutil,uuid
from pathlib import Path

def test_cache():
    test=Path(".runtime")/uuid.uuid4().hex
    test.mkdir()
    shutil.copy("setup.py",test)
    vendor=test/".runtime/vendor"
    vendor.mkdir(parents=True)
    for expected in ("FileNotFoundError","React checksum mismatch"):
        if expected.startswith("React"):
            (vendor/"react.js").write_bytes(b"invalid")
        p=subprocess.run([sys.executable,"-IB","setup.py","offline"],cwd=test,capture_output=True)
        assert p.returncode and expected.encode('ascii') in p.stderr,p.stderr
        print(expected,"rejected",p.returncode)

if __name__=="__main__":
    test_cache()
