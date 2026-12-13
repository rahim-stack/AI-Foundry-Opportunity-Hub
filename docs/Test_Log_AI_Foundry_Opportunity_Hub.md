# Appendix: Test log, AI Foundry Opportunity Hub prototype

**Build tested:** Power Apps canvas app "AI Foundry Opportunity Hub" with six SharePoint lists (AIF_Opportunities, AIF_Assessments, AIF_DecisionLog, AIF_Benefits, AIF_Notifications, AIF_Settings) and two Power Automate flows (AIF Acknowledge new opportunity, AIF Decision notice).
**Environment:** LSBU Microsoft 365 tenant, Power Apps default environment, Studio preview at laptop size (1366 x 768) and, after the responsive change, at phone size (iPhone 12, 390 x 844).
**Date run:** 13 December 2026
**Data:** invented test data only (example.ac.uk personas). Flow emails go to one team test mailbox only.
**Tester:** Muneeb Hassan (Business Analyst and Tester), with Rahim for the build checks

## Functional test cases

| ID | Area | Test | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| TC01 | Home, roles | Open the app with no role chosen | Requester (Alex Morgan) selected by default; only Home, Submit an idea and My requests in the menu | As expected | Pass |
| TC02 | Home, roles | Choose "Digital Project Manager" | Header shows Sam Taylor; Triage, Pipeline, Benefits, Dashboard and Hackathon appear in the menu | As expected | Pass |
| TC03 | Submit | Press Submit with all fields empty | Message asks for a short name, a one sentence problem and the team; nothing saved | As expected | Pass |
| TC04 | Submit | Enter "lots" in Times a month | Message says these fields must be numbers; nothing saved | As expected | Pass |
| TC05 | Submit | Type an idea about room bookings in a spreadsheet | Similar ideas panel lists existing ideas that share words (AIF-0002, AIF-0004, AIF-0005) | As expected; the match is broad, so some suggestions are only loosely related | Pass |
| TC06 | Submit | Submit a complete idea (Estates and Facilities, 40 times a month, 2 people, 0.25 hours) | Confirmation screen with next reference number and "what happens next" steps | Reference AIF-0022 shown | Pass |
| TC07 | Submit | Check SharePoint after TC06 | New Opportunities row (Stage Submitted), DecisionLog "Submitted" row, Notifications row to requester | All three rows created | Pass |
| TC08 | My requests | Open My requests as Alex Morgan | Only Alex's ideas listed, newest first, with plain status wording | AIF-0022, 0013, 0009, 0005 listed with plain status | Pass |
| TC09 | My requests | Select AIF-0009 (Waiting for requester) | Question from the Foundry shown with a reply box and Send answer button; history listed | As expected | Pass |
| TC10 | Triage | Open Triage as DPM | Submitted, Scoping and Waiting items listed oldest first, with personal data, sensitive and hackathon flags in words | As expected | Pass |
| TC11 | Triage | Leave all five criteria at 3 | Weighted score 60 out of 100, "worth considering" | 60, worth considering | Pass |
| TC12 | Triage | Score AIF-0022 as 4, 5, 2, 2, 4 | Score 85 (20x4/5 + 25x5/5 + 15x4/5 + 15x4/5 + 25x4/5), "strong candidate" | 85, strong candidate | Pass |
| TC13 | Triage | Enter 0.05 hours after for AIF-0022 | (0.25 minus 0.05) x 40 x 12 x 2 = 192 hours a year, about £4,800 at £25 an hour | 192 hours, £4,800 | Pass |
| TC14 | Triage | Choose an outcome but leave the reason empty | Decision blocked with message asking for a reason of at least 10 characters | As expected | Pass |
| TC15 | Triage | Record "Take forward" for AIF-0022 | Stage Backlog, Outcome Taken forward; Assessment row, estimated Efficiency benefit (192 h), DecisionLog and Notification rows created | All rows created with the correct values | Pass |
| TC16 | Triage | Record "Need more information" for AIF-0023 with a question | Stage Waiting for requester; the question saved in InfoRequest and shown to the requester | As expected | Pass |
| TC17 | Pipeline | Move AIF-0006 (personal data, DPIA Required) to In build | Move blocked: data protection check must be Complete | Blocked with that message | Pass |
| TC18 | Pipeline | Assign engineer and owner to AIF-0022, move to In build | Item moves to In build; DecisionLog "Stage change" row added | As expected | Pass |
| TC19 | Pipeline | Move AIF-0005 to Live without the owner tested box ticked | Move blocked: nothing goes live without a named business owner who has tested it | Blocked with that message | Pass |
| TC20 | Pipeline | View In build stage | AIF-0011 (19 days in stage, limit 14) shown with red border and "STUCK" | As expected | Pass |
| TC21 | Benefits | Record an Actual benefit for AIF-0004 (In build) | Blocked: actual benefits only after the solution is live | Blocked with that message | Pass |
| TC22 | Benefits | Select AIF-0001 | Estimated and actual benefits listed separately with dates and basis | Estimated 4,320 h and actual 3,888 h shown separately | Pass |
| TC23 | Dashboard | Open the governance dashboard | Counts and totals match the lists; estimates and actuals never added together | 22 recorded, 7 in delivery, 4 delivered, 2 stuck; actual 4,152 h (3,888 + 264) and £1,200 against 13,774 h and £6,000 estimated | Pass |
| TC24 | Hackathon | Add two ideas for "Registry hackathon, Dec 2026 (test)" | Two Submitted items with consecutive references and Source Hackathon | AIF-0024 and AIF-0025 created | Pass |
| TC25 | Settings | As Admin, change Strategic alignment weight from 20 to 30, then back to 20 | Each save is stored in AIF_Settings; a red note appears while the total is not 100 | Saved as 30 (total 110, note shown), then 20 (total 100) | Pass |
| TC26 | Flow 1 | Create new items (TC16 submission and TC24 hackathon) | "AIF Acknowledge new opportunity" runs once per new item and emails the test mailbox | Three runs, all Succeeded (run time about 20 seconds); inbox check by Saeed | Pass |
| TC27 | Flow 2 | Record a decision (TC16) and also create Submitted log rows (TC24) | "AIF Decision notice" runs only for "Decision:" rows (trigger condition) | One run, Succeeded; no runs for Submitted rows | Pass |
| TC28 | Accessibility | Run the Power Apps App checker | No accessibility errors | First run: 15 "missing tab stop" errors on galleries; after fix (D05): 0 | Pass after fix |
| TC29 | Access by role | Check menus for Requester, Engineer, Governance and Admin | Each role sees only the screens in the role access matrix | As expected | Pass |

## Defects found and fixed during testing

| ID | Found in | Problem | Fix | Retest |
|---|---|---|---|---|
| D01 | Build | Classic buttons do not accept an AccessibleLabel property, so the first paste of the Home screen failed | Used the Tooltip property for the button label | Pass |
| D02 | Submit | "How often does it happen? (times a month)" label overlapped the next label | Shortened labels to "Times a month", "People who do it", "Hours each time" | Pass |
| D03 | Triage | Sliders kept the last item's scores when a new item was selected | Gallery OnSelect now resets the five sliders, reason, outcome and hours | Pass |
| D04 | Triage | Outcome dropdown showed "Take forward" before the DPM chose anything | Outcome reset to blank when the screen opens | Pass |
| D05 | All screens | App checker: 15 galleries had no tab stop, so keyboard users could not reach them | TabIndex set to 0 on every gallery | Pass (0 errors) |
| D06 | Settings | A second change to the same weight in one visit appeared not to save | Retest showed each save takes several seconds to reach SharePoint; the first check was made too early. Two saves in a row now confirmed | Closed (not a defect) |
| D07 | Header | When a role could not see a menu item, the hidden button left a gap in the menu | Each menu button now starts where the previous visible one ends | Pass |
| D08 | Home | Business area dropdown on the Submit form showed "Academic Schools" before the user chose; Cancel kept old answers | Dropdown starts blank; Cancel clears the form | Pass |
| D09 | Pipeline, Triage | After moving or deciding an item, the detail panel still showed the item that had left the list | Lists reselect the first remaining item after each action | Pass |
| D10 | Settings | No warning when weights did not add up to 100 | Total shown in red with "(must be 100)" | Pass |
| D11 | Pipeline | After a gate blocked a move, choosing another stage kept the old "Blocked" message and selected no item | Choosing a stage, an item or the "Only work allocated to me" box clears the message and reselects the first item | Pass |
| D12 | Hackathon | Business area showed "Academic Schools" before the user chose, so a whole batch could be saved under the wrong area | Dropdown starts blank and is required (marked *); the form clears after saving | Pass |
| D13 | Triage | Cards showed "27 days" without saying what was counted, while the dashboard counts days in stage | Card now reads "submitted 27 days ago" | Pass |
| D14 | Triage, Pipeline, Benefits | Clicking the words or the shape inside a list row did not run the list's own OnSelect, so the resets from D03 and D11 only ran when an empty part of the row was clicked | Every label and shape inside a list row now passes the click to its list (Select(Parent)); the Benefits form also clears when another idea is selected | Pass |
| D15 | Pipeline | A long history line wrapped over the "By ..." line under it | History rows made taller with the text aligned to the top | Pass |

## Retest after UI improvements (13 December)

All ten screens were rebuilt from the corrected source files. App checker: 0 errors, 0 accessibility issues, 23 delegation warnings (see below). TC01, TC02, TC03, TC25 and TC29 were run again and passed.

## Retest after screenshot review (13 December, later)

While taking the report screenshots, five more faults were found (D11 to D15). The Home, Triage, Pipeline, Benefits and Hackathon screens were rebuilt from the corrected source and the app checker was run again (0 errors, 0 accessibility issues, 23 delegation warnings). TC10, TC17, TC20 and TC24 were repeated and passed; selecting a new idea in Triage now resets the sliders to 3, and choosing another stage in Pipeline clears the old message and selects the first item. In total fourteen defects were fixed (D01 to D05 and D07 to D15); D06 was a testing error.

## Change after review: responsive layout (13 December, final build)

The team reviewed the app at the size of a mobile phone, and the fixed layout was not readable. All 10 screens have been rebuilt to respond to the width of the window: the App layout setting is Responsive, screens on wide windows are stretched, and screens less than 1,000 pixels wide are one column that scrolls, while the menu scrolls horizontally. Each screen was then previewed at phone size and laptop size in the Studio to confirm that the design had been successful at both sizes. The new layout had 4 layout problems that were resolved prior to publishing:

| ID | Screen | What we saw | Fix | Status |
|---|---|---|---|---|
| L1 | Dashboard, Hackathon, My requests | Menu buttons showed the word "false" instead of the screen name | Menu text formula rebuilt | Pass |
| L2 | All screens | The screen title wrapped onto two lines on a phone | Title is narrower and slightly smaller on a phone | Pass |
| L3 | Triage, My requests | Long titles in the list wrapped over the reference and status lines | List rows are taller on a phone and the title has room for two lines | Pass |
| L4 | Settings | Criterion names were cut off next to the input boxes | On a phone the name sits on its own line above the box and the Save button | Pass |

These are excluded from the list of fourteen above since they came from the new layout. App checker following the change: 0 errors, 0 accessibility problems, 23 delegation warnings, same as before. This app was re-released on 13 December 2026.

## Known limitations (not defects)

- Delegation warnings (23) remain because some filters use functions SharePoint cannot run on the server. With fewer than 500 test rows this has no effect; a live service would need indexed columns or Dataverse.
- The role switcher on the Home screen is for demonstration only. A live version would use the signed in Microsoft 365 user and security groups.
- The duplicate check is word based and may suggest loosely related ideas.
- The application is created for laptop and desktop users first in accordance with the client's request. On a phone each screen is a single column; this was tested in the Studio phone preview, not on a real handset.
