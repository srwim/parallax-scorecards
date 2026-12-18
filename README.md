# Parallax scorecards

Signed results from [AROK Parallax](https://parallax.arok.ai): what each tested app sends off the machine, with the evidence. Browse them at **https://parallax.arok.ai**.

## Layout

| Path | Contents |
| --- | --- |
| `scorecards/<app>/<version>/<date>/` | `scorecard.json` (the record), `scorecard.sig`, `evidence.zip`, `scorecard.html` (readable copy), `response.md` (the vendor's reply, if any) |
| `apps/<app>.json` | The reviewed vendor claim and disclosed destinations each run was graded against, with sources |
| `keys/arok-signing.pub.pem` | AROK's public signing key |
| `METHOD.md` | How apps are tested |
| `site/` | The site build. It verifies every signature and evidence hash and refuses to publish on any failure |

## Check a scorecard yourself

```
parallax verify scorecards/<app>/<version>/<date>/scorecard.json
```

Or without Parallax: the signature is ECDSA P-256 over SHA-256 of `scorecard.json` (IEEE P1363 form), and `evidence_sha256` inside it is the SHA-256 of `evidence.zip`. `site/build.py` does both checks in about twenty lines.

Signing key fingerprint (SHA-256 of the public key): `D97CC81CD76820A55A6DD5B9BB2B157220376B6F874BBB21910E161F68E0ECBF`, also shown in the site footer.

## History is the audit trail

Scorecards are added, never edited. A retest is a new dated folder; a vendor's reply is added beside the card it answers. Git history shows every change.
