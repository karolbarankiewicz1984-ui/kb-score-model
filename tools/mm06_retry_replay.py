"""Read-only historical MM-06 repeat regression. Public source archives only.
Historical clocks are test fixtures, not a way to publish old snapshots.
No provider credentials, R2 client, or publication of replay ZIPs.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
from zipfile import ZipFile
from github_models.panel_export import build, decode, encode, digest, stamp
from tools.panel_prepare import fetch
from tools import panel_quality_prepare as quality
from tools.panel_quality_attach import attach
from tools.panel_publish import publish, check
from tests.test_panel_private_sync import Storage

CASES={
 "2026-12-12":dict(ids={"abc":48905881141,"odds":48907280977,"audit":48791944838,"abc_audit":48907280974},
                   artifacts=[16586873706,16586258682,16525163730,16587083788],
                   first="2026-12-12T03:50:27.587683Z",second="2026-12-12T10:26:30.860815Z",reserved=223),
 "2026-12-13":dict(ids={"abc":49037950274,"odds":49039714388,"audit":48963612673,"abc_audit":49039714376},
                   artifacts=[16644890609,16644990138,16613190175,16645110320],
                   first="2026-12-13T02:28:01.232071Z",second="2026-12-13T08:20:49.556832Z",reserved=324)
}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--day",required=True,choices=CASES)
    day=parser.parse_args().day
    c=CASES[day];ids=c["ids"]
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);paths={k:root/(k+".zip") for k in ids}
        actual=[fetch("forecast",ids["abc"],paths["abc"],attempt=1),
                fetch("odds",ids["odds"],paths["odds"],attempt=1),
                fetch("audit",ids["audit"],paths["audit"],attempt=1),
                fetch("abc_audit",ids["abc_audit"],paths["abc_audit"],attempt=1,source=(ids["abc"],1))]
        assert actual==c["artifacts"],("wrong_historical_artifacts",actual)
        base=root/"base.zip";old=root/"first.zip";new=root/"second.zip"
        build(paths["abc"],paths["odds"],paths["audit"],day,ids,base,abc_audit_path=paths["abc_audit"])
        original_progress=quality.receipt_progress
        with patch.object(quality,"receipt_progress",side_effect=lambda root,at:original_progress(root,c["first"])):
            result=quality.prepare(base,old)
        assert result["verification"]["status"]=="PASS"
        assert result["verification"]["settlements_checked"]==20114
        assert result["verification"]["independent_fixtures"]==1029
        with ZipFile(old) as z:
            m=decode(z.read("AUDIT.json"))["mm06"]
        assert m["holdout_progress"]["reserved_fixtures"]==c["reserved"]
        with tempfile.TemporaryDirectory() as receipts:
            pr=original_progress(Path(receipts),c["second"])
        assert encode({k:v for k,v in pr.items() if k!="as_of_utc"})==encode({k:v for k,v in m["holdout_progress"].items() if k!="as_of_utc"})
        attach(base,m["report"],pr,new)
        storage=Storage(old.read_bytes())
        assert publish(storage,"test",new,clock=lambda:stamp(c["second"]))=="unchanged"
        assert storage.old==old.read_bytes() and not storage.puts
        assert publish(storage,"test",old,clock=lambda:stamp(c["second"]))=="unchanged"
        assert not storage.puts
        print("MM06_HISTORICAL_REPEAT_PASS",day,json.dumps({"reserved":c["reserved"],"put_count":len(storage.puts),"report_sha256":digest(encode(m["report"]))}))

if __name__=="__main__":main()
