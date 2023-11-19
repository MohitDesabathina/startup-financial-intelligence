from registry import Registry
from simulation import Config
import time,uuid
from pathlib import Path

db=Registry(Path(".runtime")/(uuid.uuid4().hex+".db"))
rows=["elapsed_ns"]
for i in range(1500):
    c=Config(key=f"{i:032x}",new=10+i%100)
    t=time.perf_counter_ns()
    result=db.run(c)
    elapsed=time.perf_counter_ns()-t
    if i>=1000:rows.append(str(elapsed))
    assert len(result["months"])==24
Path("evidence/hot.csv").write_text("\n".join(rows)+"\n")

