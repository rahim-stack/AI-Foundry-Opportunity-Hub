# AI Foundry Opportunity Hub (prototype)

CSI_6_ICT ICT Project Management in Practice, Team L07, London South Bank University, 2026-27.

A Microsoft Power Platform prototype of the project management interface for the LSBU AI Foundry: a Digital Front Door for ideas, triage and weighted assessment, a pipeline with stage gates, hackathon bulk entry, benefits capture (estimated and actual kept apart) and a governance dashboard. All data is invented test data.

## What is in this repository

| Folder | Contents |
|---|---|
| `src/` | Power Apps source for each screen in pa.yaml format (paste format used to build the app) |
| `tools/` | `gen_app.py` builds the screen YAML; `responsive.py` turns each screen into the responsive layout; `gen_data.py` and `data.json` hold the test data; `gen_drawio.py` builds the diagrams |
| `docs/` | Draw.io diagrams (workflow, data model, architecture, role access), the test log and `phone_view/` (each screen at phone size) |
| `export/` | `AI-Foundry-Opportunity-Hub.msapp` (the app, open in Power Apps Studio) and the two flow packages (`.zip`, import in Power Automate) |

## Platform

- Power Apps canvas app with a responsive layout, standard connectors only
- SharePoint Online lists: AIF_Opportunities, AIF_Assessments, AIF_DecisionLog, AIF_Benefits, AIF_Notifications, AIF_Settings
- Power Automate: "AIF Acknowledge new opportunity" (new item in AIF_Opportunities) and "AIF Decision notice" (new item in AIF_DecisionLog where ActionType starts with "Decision:")
- No Power BI or premium licence was available, so the dashboard is built inside the app with HTML text controls

## Layout

The screens are designed on a 1366 x 768 grid for laptops and desktops, as the client asked. In Settings, Display, the app has **Scale to fit** turned off, so the layout responds to the window:

- 1,000 pixels wide or more: panels keep their places and stretch with the window; the page scrolls down if the window is short.
- Under 1,000 pixels (a phone): every control goes into one column in reading order, the page scrolls down and the menu scrolls sideways.

Each screen has a container `conBody_<screen>` (scrolls down) holding `conMain_<screen>`. Most formulas use `App.Width < 1000` to choose the phone value, for example `X: =If(App.Width < 1000, 16, Parent.Width * 24 / 1366)`. `responsive.py` writes these formulas from the 1366 x 768 design, so a screen is still edited in one place (`gen_app.py`).

## Scoring rule

Each criterion is scored 1 to 5. Complexity and resource requirements are "lower is better", so the app uses 6 minus the score for those two.

Weighted score = sum of (weight x adjusted score / 5), with weights 20, 25, 15, 15, 25 (total 100), so the result is 0 to 100.

Estimated time saved per year = (hours before minus hours after) x times a month x 12 x people.

## How to rebuild

1. Create the six SharePoint lists with the columns listed in `docs` (data model page).
2. Load the test data from `tools/data.json`.
3. Create a blank canvas app, add the six lists as data sources, and in Settings, Display turn off **Scale to fit**.
4. Run `python tools/gen_app.py` from the repository folder if you changed anything, then paste each file in `src/` into the Tree view (right click a screen, Paste).
5. Recreate the two flows as described above, sending to a test mailbox only.

## Quicker restore from the exports

1. Power Apps Studio: Open, Browse files, choose `export/AI-Foundry-Opportunity-Hub.msapp`, then reconnect the six lists in Data.
2. Power Automate: My flows, Import, Import package (legacy), choose each flow `.zip`, select your own SharePoint and Outlook connections, change the site and list in the trigger to your own copy, and change the email recipient to your own test mailbox.
