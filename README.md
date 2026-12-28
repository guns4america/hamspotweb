# HamSpot Web
Static public website for HamSpot at https://hamspot.live. Developed by Guns4America / K9GFA.

## Development
No npm install or build step: serve this directory using `python -m http.server 8000` and open http://localhost:8000/. The site consists of HTML, CSS, vanilla JavaScript, and screenshots provided by the developer.

## Deployment
GitHub Pages serves the root of the main branch. The domain is hamspot.live. DNS is managed by the domain registrar; use the current GitHub Pages custom-domain instructions and enforce HTTPS after DNS validation. Keep GitHub Pages as the website host; app Firebase services are unchanged.

## Maintenance
- Update compatibility evidence only from verified hardware reports; mark earlier builds and pending tests.
- Update NanoVNA release details, asset URL and checksum when a new stable firmware is physically validated.
- Replace screenshots using developer-provided images only; avoid displaying credentials, personal data, or private radio messages.
- Internal test links require enrollment. Update the download wording when the app's release status changes.
- The website privacy page describes this static site only. The app privacy draft must be reviewed and approved before publishing as an app policy.
- This site does not contain live RF data or external analytics scripts. All depicted reports are screenshots of the Android app.
