"""Builds one draw.io file with four pages: workflow, data model, architecture, role access."""
from xml.sax.saxutils import escape

BOX = "rounded=1;whiteSpace=wrap;html=1;strokeColor=#333333;fillColor=#FFFFFF;fontColor=#1A1A1A;fontSize=11;arcSize=12;"
KEY = "rounded=1;whiteSpace=wrap;html=1;strokeColor=#0F6CBD;fillColor=#EAF3FC;fontColor=#1A1A1A;fontSize=11;arcSize=12;"
START = "ellipse;whiteSpace=wrap;html=1;strokeColor=#333333;fillColor=#F2F2F2;fontSize=11;"
DIAMOND = "rhombus;whiteSpace=wrap;html=1;strokeColor=#333333;fillColor=#FFFFFF;fontSize=11;"
EDGE = "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#333333;endArrow=block;endFill=1;fontSize=9;labelBackgroundColor=#FFFFFF;"
DASHED = EDGE + "dashed=1;"
NOTE = "text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize=10;fontColor=#333333;"
CONTAINER = "rounded=0;whiteSpace=wrap;html=1;dashed=1;strokeColor=#666666;fillColor=none;verticalAlign=top;align=left;spacingLeft=8;spacingTop=4;fontSize=12;fontStyle=1;"
GROUP = "rounded=0;whiteSpace=wrap;html=1;strokeColor=#333333;fillColor=#FAFAFA;verticalAlign=top;align=center;spacingTop=4;fontSize=12;fontStyle=1;"


class Page:
    def __init__(self, name, pid):
        self.name, self.pid, self.cells, self.n = name, pid, [], 0

    def nid(self):
        self.n += 1
        return f"{self.pid}-{self.n}"

    def v(self, label, x, y, w, h, style=BOX, parent="1"):
        i = self.nid()
        self.cells.append(f'<mxCell id="{i}" value="{escape(label, {chr(34): "&quot;"})}" style="{style}" vertex="1" parent="{parent}">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    def e(self, s, t, label="", style=EDGE, extra="", points=None):
        i = self.nid()
        pts = ""
        if points:
            pts = '<Array as="points">' + "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points) + "</Array>"
        self.cells.append(f'<mxCell id="{i}" value="{escape(label, {chr(34): "&quot;"})}" style="{style}{extra}" edge="1" parent="1" source="{s}" target="{t}">'
                          f'<mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>')
        return i

    def xml(self):
        return (f'<diagram id="{self.pid}" name="{self.name}"><mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" '
                f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1800" pageHeight="900" math="0" shadow="0"><root>'
                f'<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(self.cells) + "</root></mxGraphModel></diagram>")


# ------------------------------------------------------------------ 1. Workflow
p1 = Page("1 Opportunity workflow", "wf")
start = p1.v("Requester submits idea<br>(Digital Front Door)", 40, 200, 150, 70, START)
sub = p1.v("<b>Submitted</b><br>Reference issued<br>Acknowledgement email", 240, 200, 160, 70)
scope = p1.v("<b>Scoping</b><br>DPM scores five criteria<br>(weighted 0 to 100)", 450, 200, 170, 70)
dec = p1.v("<b>Decision</b><br>reason required", 670, 190, 140, 90, DIAMOND)
wait = p1.v("<b>Waiting for requester</b><br>Question shown in My requests", 660, 40, 160, 60)
defer = p1.v("<b>Deferred</b><br>revisit later", 900, 120, 150, 50)
closed_nb = p1.v("<b>Closed</b><br>Declined, Duplicate, Redirected<br>or Solved with advice", 900, 290, 190, 60)
back = p1.v("<b>Backlog</b><br>Estimated benefit recorded", 670, 420, 140, 60, KEY)
build = p1.v("<b>In build</b><br>AI Foundry Engineer", 920, 420, 140, 60, KEY)
test = p1.v("<b>Business testing</b><br>Business owner tests", 1170, 420, 140, 60, KEY)
live = p1.v("<b>Live</b><br>Requester told<br>who owns it", 1420, 420, 140, 60, KEY)
ben = p1.v("<b>Benefits review</b><br>Actual benefit recorded", 1630, 420, 140, 60, KEY)
closed_d = p1.v("<b>Closed</b><br>Delivered", 1645, 580, 110, 50)

p1.e(start, sub)
p1.e(sub, scope)
p1.e(scope, dec)
p1.e(dec, wait, "Need more information", extra="exitX=0.5;exitY=0;entryX=0.5;entryY=1;")
p1.e(wait, scope, "Requester replies", extra="exitX=0;exitY=0.5;entryX=0.5;entryY=0;", points=[(535, 70)])
p1.e(dec, defer, "Defer", extra="exitX=0.75;exitY=0.25;entryX=0;entryY=0.5;")
p1.e(dec, closed_nb, "Decline, duplicate,<br>redirect, advice", extra="exitX=0.75;exitY=0.75;entryX=0;entryY=0.5;")
p1.e(dec, back, "Take forward", extra="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
p1.e(back, build, "Engineer assigned;<br>DPIA complete if<br>personal data")
p1.e(build, test)
p1.e(test, live, "Named business<br>owner has tested")
p1.e(live, ben)
p1.e(ben, closed_d)
p1.v("Decision notice email sent for every outcome. Any active stage held for more than 14 days (Settings) is flagged as Stuck on the pipeline and dashboard.",
     40, 600, 560, 40, NOTE)

# ------------------------------------------------------------------ 2. Data model
p2 = Page("2 Data model", "dm")
TABLE = "swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=28;horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=0;marginBottom=0;html=1;strokeColor=#333333;fillColor=#EAF3FC;fontSize=12;"
ROW = "text;strokeColor=none;fillColor=#FFFFFF;align=left;verticalAlign=middle;spacingLeft=6;html=1;fontSize=10;"


def table(page, title, rows, x, y, w):
    h = 28 + 18 * len(rows)
    t = page.v(title, x, y, w, h, TABLE)
    for k, r in enumerate(rows):
        page.v(r, 0, 28 + 18 * k, w, 18, ROW, parent=t)
    return t


opp = table(p2, "AIF_Opportunities", ["<b>PK</b> OppRef (AIF-0001)", "Title", "Problem", "WhoHasIt", "BusinessArea", "TimesPerMonth", "PeopleInvolved",
                                      "HoursPerTask", "CurrentTools", "PersonalData (yes/no)", "FinancialData (yes/no)", "Sensitive (yes/no)", "Source (Request / Hackathon)",
                                      "HackathonName", "Category", "Stage", "Outcome", "DecisionReason", "WeightedScore", "DPIAStatus", "BusinessOwner",
                                      "OwnerTested (yes/no)", "AssignedEngineer", "RequesterName", "RequesterEmail", "SubmittedOn", "StageChanged",
                                      "DuplicateOf", "InfoRequest", "RequesterReply"], 560, 40, 250)
ass = table(p2, "AIF_Assessments", ["<b>FK</b> OppRef", "StrategicAlignment (1 to 5)", "BenefitPotential (1 to 5)", "Complexity (1 to 5)",
                                    "ResourceRequirements (1 to 5)", "SpeedToValue (1 to 5)", "WeightedScore (0 to 100)", "Notes", "AssessedBy", "AssessedOn"], 120, 40, 240)
log = table(p2, "AIF_DecisionLog", ["<b>FK</b> OppRef", "ActionType", "FromStage", "ToStage", "Reason", "ByName", "ByRole", "ActionAt"], 120, 380, 240)
benf = table(p2, "AIF_Benefits", ["<b>FK</b> OppRef", "Category (six types)", "BenefitType (Estimated / Actual)", "BusinessArea", "HoursBefore", "HoursAfter",
                                  "TimesPerMonth", "People", "HoursPerYear", "PoundsPerYear", "Description", "Baseline", "RecordedBy", "RecordedOn"], 1010, 40, 250)
note = table(p2, "AIF_Notifications", ["<b>FK</b> OppRef", "ToName", "ToEmail", "Message", "SentAt", "Channel"], 1010, 380, 250)
sett = table(p2, "AIF_Settings", ["SettingType", "Title / SettingValue", "Weight (or parameter value)", "SortOrder", "Direction", "IsActive"], 1010, 560, 250)
ER = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#333333;endArrow=ERmany;startArrow=ERmandOne;endFill=0;startFill=0;fontSize=9;labelBackgroundColor=#FFFFFF;"
p2.e(opp, ass, "1 to many", ER, "exitX=0;exitY=0.12;entryX=1;entryY=0.5;")
p2.e(opp, log, "1 to many", ER, "exitX=0;exitY=0.75;entryX=1;entryY=0.5;")
p2.e(opp, benf, "1 to many", ER, "exitX=1;exitY=0.12;entryX=0;entryY=0.5;")
p2.e(opp, note, "1 to many", ER, "exitX=1;exitY=0.6;entryX=0;entryY=0.5;")
p2.v("AIF_Settings holds stages, criteria weights, business areas, categories, outcomes and parameters (stuck days, hourly rate). The app reads it at start, so it is not linked by key.",
     1010, 700, 260, 70, NOTE)

# ------------------------------------------------------------------ 3. Architecture
p3 = Page("3 Solution architecture", "ar")
p3.v("LSBU Microsoft 365 tenant (Microsoft 365 A3 student licence, standard connectors only)", 220, 20, 1140, 620, CONTAINER)
users = p3.v("<b>Users</b><br>Requester<br>Digital Project Manager<br>AI Foundry Engineer<br>Governance panel<br>Foundry admin", 30, 220, 150, 130, BOX)
app = p3.v("Power Apps canvas app<br>AI Foundry Opportunity Hub", 260, 70, 360, 380, GROUP)
screens = ["Home and role choice", "Submit an idea (Digital Front Door)", "My requests", "Triage and assessment", "Pipeline", "Benefits",
           "Governance dashboard", "Hackathon bulk entry", "Settings (admin)"]
for k, s in enumerate(screens):
    p3.v(s, 30, 50 + 35 * k, 300, 28, "rounded=1;whiteSpace=wrap;html=1;strokeColor=#999999;fillColor=#FFFFFF;fontSize=10;", parent=app)
sp = p3.v("SharePoint Online lists<br>(Saeed's OneDrive site)", 760, 70, 260, 280, GROUP)
for k, s in enumerate(["AIF_Opportunities", "AIF_Assessments", "AIF_DecisionLog", "AIF_Benefits", "AIF_Notifications", "AIF_Settings"]):
    p3.v(s, 30, 50 + 36 * k, 200, 28, "rounded=1;whiteSpace=wrap;html=1;strokeColor=#999999;fillColor=#FFFFFF;fontSize=10;", parent=sp)
pa = p3.v("Power Automate<br><br>Flow 1: acknowledge new opportunity<br>Flow 2: decision notice", 760, 450, 260, 110, BOX)
mail = p3.v("Office 365 Outlook<br>(test mailbox only)", 1120, 470, 200, 70, BOX)
entra = p3.v("Microsoft Entra ID<br>(LSBU account)", 1120, 90, 200, 50, BOX)
p3.e(users, app, "use", extra="entryX=0;entryY=0.4;")
p3.e(app, sp, "read and write<br>(SharePoint connector)", extra="exitX=1;exitY=0.3;entryX=0;entryY=0.4;")
p3.e(sp, pa, "item created<br>(trigger)", extra="exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
p3.e(pa, mail, "send email")
p3.e(app, entra, "sign-in (single sign-on)", DASHED, "exitX=0.5;exitY=0;entryX=0.5;entryY=0;", points=[(440, 50), (1220, 50)])
p3.v("No Power BI or premium connectors in the licence, so the dashboard is built inside the app.", 260, 580, 460, 40, NOTE)

# ------------------------------------------------------------------ 4. Role access
p4 = Page("4 Role access", "ra")
roles = ["Requester", "Digital Project<br>Manager", "AI Foundry<br>Engineer", "Governance", "Admin"]
screens4 = ["Submit an idea", "My requests", "Triage and assessment", "Pipeline (move stages)", "Pipeline (progress notes)", "Benefits", "Dashboard",
            "Hackathon bulk entry", "Settings"]
access = {
    "Requester": [1, 1, 0, 0, 0, 0, 0, 0, 0],
    "Digital Project<br>Manager": [1, 1, 1, 1, 1, 1, 1, 1, 0],
    "AI Foundry<br>Engineer": [1, 1, 0, 0, 1, 0, 1, 0, 0],
    "Governance": [1, 1, 0, 0, 0, 0, 1, 0, 0],
    "Admin": [1, 1, 1, 1, 1, 1, 1, 1, 1],
}
HEAD = "rounded=0;whiteSpace=wrap;html=1;strokeColor=#333333;fillColor=#EAF3FC;fontStyle=1;fontSize=11;"
CELL = "rounded=0;whiteSpace=wrap;html=1;strokeColor=#333333;fillColor=#FFFFFF;fontSize=11;"
x0, y0, cw, rw, ch = 40, 40, 200, 130, 34
p4.v("Screen / action", x0, y0, cw, 44, HEAD)
for j, r in enumerate(roles):
    p4.v(r, x0 + cw + j * rw, y0, rw, 44, HEAD)
for i, s in enumerate(screens4):
    y = y0 + 44 + i * ch
    p4.v(s, x0, y, cw, ch, CELL + "align=left;spacingLeft=6;")
    for j, r in enumerate(roles):
        p4.v("Yes" if access[r][i] else "", x0 + cw + j * rw, y, rw, ch, CELL)

open("AI_Foundry_Diagrams.drawio", "w").write(
    '<mxfile host="app.diagrams.net" type="device">' + p1.xml() + p2.xml() + p3.xml() + p4.xml() + "</mxfile>")
print("ok")
