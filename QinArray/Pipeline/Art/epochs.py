"""Extract the 28 observations from a complete UE -QinMovie -QinStars capture.
They are only used to orchestrate the score. The runtime never reads this CSV."""
import re, csv, sys
from pathlib import Path
def rows(path):
    for line in path.read_text(encoding="utf-8",errors="ignore").splitlines():
        if "QIN_EPOCH n=" in line:
            row=re.findall(r"-?\d+(?:\.\d+)?",line.split("QIN_EPOCH ")[1])
            assert len(row)==16
            yield row
if __name__=="__main__":
    obs=list(rows(Path(sys.argv[1])))
    assert [int(row[0]) for row in obs]==list(range(1,29))
    assert int(obs[-1][2])==135 and obs[-1][-1]=="1" and obs[6][-2]=="4"
    with Path(__file__).with_suffix(".csv").open("w",newline="",encoding="ascii") as file:
        w=csv.writer(file)
        w.writerow("step time ax ay bx by cx cy ax0 ay0 bx0 by0 cx0 cy0 maxdiff boundary".split())
        w.writerows(obs)
    print("Wrote 28 measured epochs.")

