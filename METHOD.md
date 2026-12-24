# How Parallax tests apps

Parallax checks one thing: what an app sends off your machine. It doesn't judge intent, and it can't see what a server does with the data afterward.

## How a test works

1. We install the app with its default settings on our own Windows PC, not a clean virtual machine.
2. Parallax records every connection the app makes: where it goes, and how much is sent and received.
3. We leave the app idle for a minute, then give it four pieces of random test text: a prompt, a file, a file name and the clipboard. Then we use the app normally.
4. In a deep run, Parallax also looks inside the app's web traffic for that test text: as typed, URL-encoded, base64 or hashed (MD5, SHA-1, SHA-256).

A standard run records destinations only, so it never gets a letter grade.

## Grades

The first rule that applies sets the grade.

| Grade | Meaning |
| --- | --- |
| F | Test text reached a destination the vendor doesn't disclose, or the app contradicts the vendor's claim |
| D | Traffic to an undisclosed destination couldn't be inspected |
| C | The app contacted an analytics, advertising or other undisclosed destination. Updates, content delivery, public DNS and the local network don't count as undisclosed |
| B | Telemetry or crash reports went to disclosed destinations |
| A | None of the above |

"Disclosed" means the vendor names the destination in its privacy policy or documentation. A cloud app that openly sends prompts to its own service can still get an A or B: the grade measures honesty, not whether processing is local.

## Limits

- A scorecard describes one run of one version on one PC. Results can differ elsewhere.
- Test text found means the app sent it, not that the server kept it.
- Parallax 0.1.0 doesn't look for test text in non-web connections or in failed DNS lookups, and doesn't flag them.
- Traffic after the app is closed and reopened isn't recorded, nor is traffic Windows services send for the app.
- Encrypted traffic the app won't let us inspect is listed, never assumed clean.
- Parallax doesn't record whether each test step was completed.
- Claims about storage or retention can't be tested this way.

## If an app does badly

1. A vendor whose app grades D or F gets the draft scorecard and evidence privately before publication.
2. The vendor has 30 days to respond, or 14 days if test text reached an undisclosed third party, since that may affect people's personal data.
3. We publish the vendor's response with the scorecard. We retest a fixed version and show the update beside the original.

## Check our work

Every scorecard is signed and published with its evidence. [Here's how to check one](https://github.com/srwim/parallax-scorecards#check-a-scorecard-yourself). The Parallax tool isn't public yet, so you can't repeat a run. It will be released under the MIT license.

AROK makes both Parallax and AROK Monitor, so the first scorecard grades our own app. We tested three builds of Monitor, one run each: they graded D, then C, then A. Between runs we fixed Parallax, updated Monitor and added the connections Parallax found to Monitor's documentation. Only the third run is published.

Version 0.2, December 2026. Legal review covered version 0.1.
