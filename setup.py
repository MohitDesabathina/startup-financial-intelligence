import hashlib,os,subprocess,sys,urllib.request,venv
from pathlib import Path
os.chdir(Path(__file__).parent)
if sys.version_info[:3]!=(3,14,11): raise SystemExit("Python 3.14.11 required")
if sys.argv[1:] not in ([],["offline"]): raise SystemExit("Expected offline or no arguments")
offline="offline" in sys.argv
root=Path(".runtime").resolve()
for name in ("tmp","vendor","wheels"):
    (root/name).mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(root/"tmp"),TMP=str(root/"tmp"),TMPDIR=str(root/"tmp"),
                  PIP_CACHE_DIR=str(root/"pip"),PIP_DISABLE_PIP_VERSION_CHECK="1")
for name,sha in {"react":"D949F1C3687AEDADCEDAC85261865F29B17CD273997E7F6B2BFC53B2F9D4C4DD","react-dom":"35F4F974F4B2BCD44DA73963347F8952E341F83909E4498227D4E26B98F66F0D"}.items():
    file=root/"vendor"/(name+".js")
    if file.exists() or offline:
        data=file.read_bytes()
    else:
        data=urllib.request.urlopen(f"https://cdn.jsdelivr.net/npm/{name}@18.3.1/umd/{name}.production.min.js",timeout=30).read()
    if hashlib.sha256(data).hexdigest().upper()!=sha:
        raise SystemExit("React checksum mismatch")
    if not file.exists():
        file.write_bytes(data)
python=Path(".venv")/("Scripts/python.exe" if os.name=="nt" else "bin/python")
if not python.exists():
    venv.create(".venv",with_pip=True)
pip=[str(python),"-m","pip"]
pins=["--only-binary=:all:","--require-hashes","-r","requirements.lock"]
if not offline:
    subprocess.run(pip+["download","-d",str(root/"wheels")]+pins,check=True)
subprocess.run(pip+["install","--no-compile","--ignore-installed","--no-index","--find-links",str(root/"wheels")]+pins,check=True)
subprocess.run(pip+["check"],check=True)

