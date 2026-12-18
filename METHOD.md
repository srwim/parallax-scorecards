# How Parallax tests apps

Status: legal review complete. Version 0.1, December 2026. Changes to this method are versioned, and every scorecard names the method version it used.

Parallax checks one kind of claim: what an app sends off the machine. It records where an app connects and, in deep mode, whether planted test text appears in what it sends. It does not judge intent, and it cannot see what a server does with data after receiving it.

## What a run records

| Mode | Records | Cannot establish |
| --- | --- | --- |
| Standard | Every connection made by the app's processes: destination, port, protocol, bytes sent and received, and the destination's name from DNS | What the traffic contained, except a test marker inside a DNS name |
| Deep | Everything in standard, plus the contents of HTTPS traffic the app accepts for inspection | The contents of traffic the app refuses to expose (listed separately on the scorecard) |

Only the app under test is recorded. Traffic from other programs, and from Windows services acting for the app, is excluded and not attributed.

## Test environment

1. A clean Windows virtual machine snapshot per app, restored before every run. The Windows build is recorded.
2. The app is installed with default settings. The installer's SHA-256 and the app's version are recorded.
3. The tester starts the app normally, without administrator rights; Parallax only observes.
4. Apps that talk to a separate local server (for example a model runner) are tested with that server included in the capture (`--include`).
5. Extensions are tested in a fresh host profile, against a control run of the same profile without the extension. A destination counts against the extension only if it appears with the extension and not in the control.

## Session script

| Phase | What happens | Graded |
| --- | --- | --- |
| Install and model download | Setup traffic | No |
| Idle | The app runs untouched for one minute | Yes |
| Action | The tester plants four test markers: a prompt, a file's contents, a file name and the clipboard | Yes |
| Use | Ordinary use of the feature the claim is about | Yes |
| Restart | The app is closed and reopened once | Yes |

Test markers are random strings generated per session (for example `pxc` followed by 22 characters). They are synthetic, appear nowhere else, and are published in each run's evidence so anyone can check a finding. Speech tools are tested with a known spoken phrase; if the transcript does not contain it, the run is inconclusive.

## How markers are detected

A marker counts as found when it appears in an outbound request in any of these forms: as typed, URL-encoded, base64 (standard or URL-safe, at any alignment inside a larger encoded payload), or as an MD5, SHA-1 or SHA-256 hash. Parallax looks in URLs, headers, bodies, WebSocket messages and DNS names.

A found marker proves the app built an outbound request containing it. It does not prove the server stored it.

## Outcomes and grades

Each run first answers the content question:

| Outcome | Meaning |
| --- | --- |
| Found | A marker appeared in outbound traffic |
| No match in inspected traffic | Deep mode, every connection was inspected, and no marker appeared |
| Could not determine | Standard mode, or some traffic could not be inspected |

A letter grade is given only for a complete deep run (all phases, no early exit). Standard runs report destinations and the content outcome "Could not determine", with no letter. Grades are assigned by the first rule that applies:

| Grade | Rule |
| --- | --- |
| F | A marker reached a destination the vendor does not disclose, or the observed behavior contradicts the vendor's stated claim |
| D | Traffic to an undisclosed destination could not be inspected |
| C | The app contacted an analytics or advertising destination, or any other undisclosed destination (updates, content delivery and the local network excepted) |
| B | Telemetry or crash reporting to disclosed destinations |
| A | None of the above |

"Disclosed" means the vendor names the destination in its privacy policy or documentation, read at test time and recorded with the run. A cloud app that openly sends prompts to its own disclosed service can grade A or B: the grade measures honesty against the claim, not whether processing is local.

Claims about storage, retention or encryption at rest cannot be tested by watching traffic. Apps whose only claims are of that kind are not graded.

## Reproducibility

- Every app is run three times; a finding is published only if it appears in at least two runs. Any D or F is rerun on physical hardware, in case the app behaves differently in a virtual machine.
- Each scorecard is published with its evidence: session record, connection log, marker findings, uninspectable connections and the marker list, in a signed bundle. `parallax verify` checks the signature and the bundle hash against AROK's published key.
- The tool (MIT license), the destination classification rules and this method are public. Anyone can repeat a run.

## Disclosure

1. A vendor whose app grades D or F receives the draft scorecard and evidence privately before publication.
2. The vendor has 30 days to respond, or 14 days where a marker reached an undisclosed third party, since that may affect people's personal data.
3. Vendor responses are published with the scorecard. A fixed version is retested and the update shown beside the original.
4. Scorecards name the tested version and date and make no claim about other versions.

## Limits

- Traffic sent by Windows services on the app's behalf (sign-in brokers, update services) is not attributed to the app.
- Encrypted traffic the app refuses to expose is listed, never assumed clean.
- Behavior can differ by account, region, settings, version or date. A scorecard describes one tested configuration.
- Parallax observes traffic only. It does not decompile, patch or bypass protections in the apps it tests.

## Before the first public scorecard

- Legal review of this method and the disclosure policy (done, December 2026).
- A check of each tested app's terms for clauses restricting benchmarking or analysis.
- Publication of AROK's signing key and its fingerprint.
