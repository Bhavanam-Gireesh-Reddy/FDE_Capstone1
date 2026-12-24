"""B1.1 changes only the pre-dispatch text predicate of the pinned B1 runtime."""
import hashlib
import json
import re
from pathlib import Path

from .. import B1

HERE = Path(__file__).resolve().parent
PARENT_HASH = "01eb3a83bef446fd926f386571396e488f359cd74976045cead55193ebaec4e9"

# Account for every character. Do not extract commands from arbitrary prose.
_GREETING = r"(?:hi|hello|good (?:morning|afternoon|evening))(?: team| support)?"
_COURTESY = r"(?:thanks|thank you)(?: very much| for your help)?"
_REASON = (r"(?:i|we) (?:accidentally )?(?:ordered|bought|purchased|selected) "
           r"(?:(?:the )?wrong (?:size|colour|color|quantity|item|model)|"
           r"(?:it |this |the item )?twice|a duplicate)")
_CONTEXT = re.compile(rf"(?:{_GREETING}|{_COURTESY}|{_REASON})", re.ASCII | re.I)


def contextual(text, strict, baseline):
    if strict(text):
        return True
    # Whole-message vetoes still apply. No inferred target or spelling repair.
    if not text.isascii() or not baseline(text):
        return False
    if not re.fullmatch(r"[A-Za-z0-9 ,.!-]+", text):
        return False
    parts = re.split(r"[,.!] +", re.sub(r"[.!]$", "", text.strip()))
    if not 2 <= len(parts) <= 4:
        return False
    directives = [part for part in parts if not _CONTEXT.fullmatch(part)]
    return len(directives)==1 and strict(directives[0])


def runtime(arm="B1.1"):
    if arm != "B1.1":
        raise ValueError("B1.1 only")
    manifest = (B1.HERE/"identity.json").read_bytes()
    if hashlib.sha256(manifest).hexdigest()!=PARENT_HASH:
        raise ValueError("B1 identity changed")
    for name, expected in json.loads(manifest)["files"].items():
        if hashlib.sha256((B1.HERE/name).read_bytes()).hexdigest()!=expected:
            raise ValueError("B1 source or evidence changed")
    ns = B1.runtime()
    strict = ns["_agent_cancel_authorization"]
    baseline = ns["_baseline_consent"]
    ns["_agent_cancel_authorization"] = lambda text: contextual(text, strict, baseline)
    return ns
