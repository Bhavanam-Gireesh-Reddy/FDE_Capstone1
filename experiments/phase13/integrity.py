"""Read-only verification of the previous evidence and the local experimental seal."""
from pathlib import Path
import hashlib
import json
import zipfile

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    original = ROOT/"docs/phase13a/evidence.json"
    if sha(original)!="08e1bafcc228cb2f83e23110330de8406a408d96c0c6c501616dfd8f2ab18a01":
        raise ValueError("Unknown reference manifest")
    manifest=json.loads(original.read_bytes())
    cache=Path.home()/"AppData/Local/Temp/ticketsense_cache"
    private={"phase3_dev_progress.json","inference_usage.json","llm_cache.json"}
    for key,expected in manifest["sha256"].items():
        path=cache/key if key in private else ROOT/key
        if not path.exists():
            path=ROOT/"docs"/key
        if sha(path)!=expected:
            raise ValueError("Protected artifact mismatch: "+key)
    with zipfile.ZipFile(ROOT/"submission/TicketSense_submission.zip") as bundle:
        if (bundle.testzip() or hashlib.sha256(bundle.read("README.md")).hexdigest()!=manifest["archived_readme"]
                or bundle.read("README.md")== (ROOT/"submission/README.md").read_bytes()):
            raise ValueError("Delivery artifact mismatch")
    paired=json.loads((ROOT/"docs/phase11d_paired_checkpoint.json").read_bytes())["predictions"]
    ledger=json.loads((cache/"inference_usage.json").read_bytes())["events"]
    if ([p["ticket_id"] for p in paired]!=[f"REV-{n:03}" for n in range(1,87)]
        or len(ledger)!=525 or ledger[439:]!=[event for p in paired for event in p["events"]]
        or len(json.loads((cache/"llm_cache.json").read_bytes()))!=519):
        raise ValueError("Private state mismatch")
    frozen=json.loads((BASE/"manifests/foundation.json").read_bytes())
    for key,expected in frozen["sha256"].items():
        if sha(BASE/key)!=expected:
            raise ValueError("Foundation mismatch: "+key)
    print("Verified",len(manifest["sha256"]),"protected and",len(frozen["sha256"]),
          "foundation files. Paired 86, cache 519, ledger 525. README difference preserved.")


if __name__=="__main__":
    verify()
