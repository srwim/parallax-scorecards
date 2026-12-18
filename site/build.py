"""Builds the public site from the scorecards in this repo.

Every scorecard is verified against AROK's published key before it is listed; one bad
signature or evidence hash fails the build, so the site never shows an unverified card.
"""
import hashlib, html, json, pathlib, shutil, sys
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, utils
import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
KEY = ROOT / "keys" / "arok-signing.pub.pem"
OUTCOME = {"found": "Marker found", "no_match": "No marker in inspected traffic", "could_not_determine": "Could not determine"}


def verify(card_dir, key):
    raw = (card_dir / "scorecard.json").read_bytes()
    sig = (card_dir / "scorecard.sig").read_bytes()
    # .NET signs in IEEE P1363 form (r || s); the cryptography library wants DER.
    der = utils.encode_dss_signature(int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big"))
    key.verify(der, raw, ec.ECDSA(hashes.SHA256()))
    card = json.loads(raw)
    if card.get("schema") not in (1, 2):
        raise ValueError(f"{card_dir}: unknown schema {card.get('schema')}")
    digest = hashlib.sha256((card_dir / "evidence.zip").read_bytes()).hexdigest().upper()
    if card.get("evidence_sha256", "").upper() != digest:
        raise ValueError(f"{card_dir}: evidence hash does not match")
    return card


def page(title, body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)}</title>
<link rel="stylesheet" href="/assets/site.css"></head><body><main>{body}</main></body></html>"""


def main():
    cards = sorted((ROOT / "scorecards").glob("*/*/*/scorecard.json"))
    if cards and not KEY.exists():
        sys.exit("keys/arok-signing.pub.pem is missing; refusing to publish unverifiable scorecards")
    key = serialization.load_pem_public_key(KEY.read_bytes()) if KEY.exists() else None
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "site" / "assets", OUT / "assets")
    rows = []
    for path in cards:
        d = path.parent
        card = verify(d, key)
        rel = d.relative_to(ROOT)
        shutil.copytree(d, OUT / rel)
        s, app = card["session"], card["session"]["app"]
        grade = card.get("grade") or "No grade"
        status = card.get("status", s.get("status", "complete"))
        outcome = "Incomplete run" if status != "complete" else OUTCOME.get(card.get("outcome", ""), "")
        response = "Yes" if (d / "response.md").exists() else "No"
        rows.append((app.get("name") or app["exe"], app.get("version") or "", s["started"][:10], grade, outcome, response, f"/{rel.as_posix()}/scorecard.html"))
    rows.sort(key=lambda r: (r[0].lower(), r[2]), reverse=False)
    table = "".join(
        f'<tr><td><a href="{html.escape(url)}">{html.escape(name)}</a></td><td>{html.escape(ver)}</td><td>{date}</td>'
        f'<td class="grade{" leak" if grade == "F" else ""}">{html.escape(grade)}</td><td>{html.escape(outcome)}</td><td>{response}</td></tr>'
        for name, ver, date, grade, outcome, response, url in rows)
    body = f"""<p class="context">AROK Parallax</p><h1>What apps send off your machine</h1>
<p class="lead">Each scorecard records where an app connected during a scripted session and, in a deep run, whether planted test text left the machine. Every card here is signed by AROK and checked against its evidence before it is published.</p>
{'<div class="table"><table><thead><tr><th>App</th><th>Version</th><th>Tested</th><th>Grade</th><th>Test text</th><th>Vendor replied</th></tr></thead><tbody>' + table + '</tbody></table></div>' if rows else '<p class="empty">No scorecards published yet.</p>'}
<h2>How this works</h2><ul class="links"><li><a href="/method/">How Parallax tests apps</a></li><li><a href="https://github.com/srwim/parallax-scorecards">Every scorecard, its evidence and its history</a></li></ul>
<footer>{('AROK signing key fingerprint (SHA-256): <span class="mono">' + hashlib.sha256(key.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)).hexdigest().upper() + '</span>') if key else 'Signing key not yet published.'}</footer>"""
    (OUT / "index.html").write_text(page("Parallax scorecards", body))
    method = markdown.markdown((ROOT / "METHOD.md").read_text(), extensions=["tables"])
    (OUT / "method").mkdir()
    (OUT / "method" / "index.html").write_text(page("How Parallax tests apps", '<p class="context"><a href="/">Parallax scorecards</a></p>' + method))
    if (ROOT / "CNAME").exists():
        shutil.copy(ROOT / "CNAME", OUT / "CNAME")
    print(f"built {len(rows)} scorecard(s)")


if __name__ == "__main__":
    main()
