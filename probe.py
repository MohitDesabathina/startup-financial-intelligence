import json,os,sys,subprocess,time,uuid,urllib.request
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
tag=uuid.uuid4().hex
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
for i in range(2):
    marker=tag
    start=time.monotonic()
    command=["cmd.exe","/d","/c","run.bat"] if os.name=="nt" else ["sh","run.sh"]
    with (root/".runtime"/(marker+".log")).open("w") as log:
        proc=subprocess.Popen(command,env={**os.environ,"RUNWAY_PROBE":marker,"RUNWAY_STOP":str(i)},stdout=subprocess.PIPE,stderr=log,text=True)
        try:
            url=proc.stdout.readline().strip().split()[-1]
            assert url.startswith("http://127.0.0.1:")
            for n in range(100):
                try:
                    result=json.load(opener.open(url+"/runs",timeout=3))
                    break
                except OSError:
                    time.sleep(.2)
            else:
                raise RuntimeError("Not ready")

            if i==0:
                req=urllib.request.Request(url+"/runs",data=b'{"key":"0123456789abcdef0123456789abcdef"}',headers={"Content-Type":"application/json","X-Lab":"local"})
                previous=json.load(opener.open(req))
                assert len(previous["months"])==24 and previous["months"][5]["anomaly"]
            else:
                assert result[0]["id"]==previous["id"]
                assert previous==json.load(opener.open(url+"/runs/"+previous["id"]))
                if os.name=="nt":
                    for theme in ("light","dark"):
                        out=root/"target"/(theme+".png")
                        out.parent.mkdir(exist_ok=True)
                        subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                            "--headless","--disable-gpu","--no-first-run","--disable-background-networking",
                            "--user-data-dir="+str(root/".runtime"/(marker+theme)),
                            "--window-size=1320,990","--virtual-time-budget=3500","--screenshot="+str(out),url+"/#"+theme],
                            check=True,timeout=40,stderr=log)
                        assert out.stat().st_size>10000
        finally:
            (root/".runtime"/(marker+str(i))).touch()
            assert proc.wait(timeout=20)==0
        print("Launcher",i+1,"exit 0",round(time.monotonic()-start,3),"s")

