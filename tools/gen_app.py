"""Generates the Power Apps YAML (pa.yaml paste format) for the AI Foundry Opportunity Hub.
Each screen is written to its own file under src/ so the source can be kept in version control."""
import os, textwrap
import responsive

BRAND = "RGBA(15, 108, 189, 1)"
BRAND_DARK = "RGBA(17, 94, 163, 1)"
TEXT = "RGBA(36, 36, 36, 1)"
MUTED = "RGBA(97, 97, 97, 1)"
BG = "RGBA(245, 245, 245, 1)"
WHITE = "RGBA(255, 255, 255, 1)"
BORDER = "RGBA(209, 209, 209, 1)"
RED = "RGBA(197, 15, 31, 1)"
GREEN = "RGBA(16, 124, 16, 1)"
AMBER_BG = "RGBA(255, 244, 206, 1)"

ROLE_CAN = {
    "submit": '=true',
    "my": '=true',
    "triage": '=varRole in ["Digital Project Manager", "Admin"]',
    "pipeline": '=varRole in ["Digital Project Manager", "AI Foundry Engineer", "Admin"]',
    "benefits": '=varRole in ["Digital Project Manager", "Admin"]',
    "dashboard": '=varRole in ["Digital Project Manager", "AI Foundry Engineer", "Governance", "Admin"]',
    "hack": '=varRole in ["Digital Project Manager", "Admin"]',
    "settings": '=varRole = "Admin"',
}
NAV = [("Home", "scrHome", "=true"), ("Submit an idea", "scrSubmit", ROLE_CAN["submit"]), ("My requests", "scrMyRequests", ROLE_CAN["my"]),
       ("Triage", "scrTriage", ROLE_CAN["triage"]), ("Pipeline", "scrPipeline", ROLE_CAN["pipeline"]), ("Benefits", "scrBenefits", ROLE_CAN["benefits"]),
       ("Dashboard", "scrDashboard", ROLE_CAN["dashboard"]), ("Hackathon", "scrHackathon", ROLE_CAN["hack"]), ("Settings", "scrSettings", ROLE_CAN["settings"])]


def fx(v):
    """Turn a formula into a YAML value (block scalar when it has several lines)."""
    v = str(v)
    if not v.startswith("="):
        v = "=" + v
    if "\n" in v or len(v) > 90 or ": " in v or "#" in v:
        return "|-\n" + textwrap.indent(v, "  ")
    return v


def ctrl(name, ctype, props, children=None, variant=None, indent=0):
    pad = " " * indent
    if ctype == "Gallery":
        # galleries need a tab stop so keyboard users can reach them (App Checker)
        props = dict(props)
        props.setdefault("TabIndex", 0)
    if ctype == "Classic/Button" and "AccessibleLabel" in props:
        # classic buttons have no AccessibleLabel; the tooltip is read out by screen readers
        props = dict(props)
        props["Tooltip"] = props.pop("AccessibleLabel")
    out = [f"{pad}- {name}:", f"{pad}    Control: {ctype}"]
    if variant:
        out.append(f"{pad}    Variant: {variant}")
    out.append(f"{pad}    Properties:")
    for k, v in props.items():
        val = fx(v)
        if val.startswith("|-"):
            lines = val.split("\n")
            out.append(f"{pad}      {k}: {lines[0]}")
            for l in lines[1:]:
                out.append(f"{pad}      {l}")
        else:
            out.append(f"{pad}      {k}: {val}")
    if children:
        out.append(f"{pad}    Children:")
        for c in children:
            if ctype == "Gallery":
                # labels and shapes inside a gallery row pass the click to the gallery,
                # so the gallery OnSelect (for example resetting the form) always runs
                lines = c.split("\n")
                ctl = next((l.strip() for l in lines if l.strip().startswith("Control:")), "")
                own = [l for l in lines if l.startswith("      ") and not l.startswith("       ")]
                if ctl in ("Control: Label", "Control: Rectangle") and not any(l.strip().startswith("OnSelect:") for l in own):
                    i = lines.index("    Properties:")
                    lines.insert(i + 1, "      OnSelect: =Select(Parent)")
                    c = "\n".join(lines)
            out.append(textwrap.indent(c, pad + "      "))
    return "\n".join(out)


def label(name, text, x, y, w, h, size=11, bold=False, color=TEXT, fill=None, extra=None):
    p = {"Text": text, "X": x, "Y": y, "Width": w, "Height": h, "Size": size, "Color": color}
    if bold:
        p["FontWeight"] = "FontWeight.Semibold"
    if fill:
        p["Fill"] = fill
    if extra:
        p.update(extra)
    return ctrl(name, "Label", p)


def button(name, text, x, y, w, h, onselect, extra=None, primary=True):
    p = {"Text": text, "X": x, "Y": y, "Width": w, "Height": h, "OnSelect": onselect, "Size": 11,
         "Fill": BRAND if primary else WHITE, "Color": WHITE if primary else BRAND,
         "HoverFill": BRAND_DARK if primary else "RGBA(235, 243, 252, 1)", "HoverColor": WHITE if primary else BRAND,
         "BorderColor": BRAND, "BorderThickness": 1, "RadiusTopLeft": 4, "RadiusTopRight": 4, "RadiusBottomLeft": 4, "RadiusBottomRight": 4}
    if extra:
        p.update(extra)
    return ctrl(name, "Classic/Button", p)


def textinput(name, x, y, w, h, hint, acc, extra=None):
    p = {"X": x, "Y": y, "Width": w, "Height": h, "HintText": hint, "AccessibleLabel": acc, "Default": '=""', "Size": 11,
         "BorderColor": "RGBA(117, 117, 117, 1)", "Color": TEXT}
    if extra:
        p.update(extra)
    return ctrl(name, "Classic/TextInput", p)


def rect(name, x, y, w, h, fill, extra=None):
    p = {"X": x, "Y": y, "Width": w, "Height": h, "Fill": fill}
    if extra:
        p.update(extra)
    return ctrl(name, "Rectangle", p)


def header(sid, title):
    """Shared header: app name, viewing-as line, and role-aware navigation."""
    kids = [rect(f"recHdr_{sid}", 0, 0, "Parent.Width", 96, BRAND),
            label(f"lblApp_{sid}", '"AI Foundry Opportunity Hub"', 24, 6, 520, 40, size=18, bold=True, color=WHITE),
            label(f"lblWho_{sid}", '"Viewing as: " & varRole & " (" & varUserName & ")   |   Test data only"', 600, 6, 742, 40, size=10, color=WHITE,
                  extra={"Align": "Align.Right"}),
            label(f"lblTitle_{sid}", f'"{title}"', 24, 104, 900, 40, size=16, bold=True)]
    x = 24
    for i, (text, target, vis) in enumerate(NAV):
        w = 128 if len(text) > 10 else 104
        cur = target == sid
        kids.append(ctrl(f"btnNav{i}_{sid}", "Classic/Button", {
            "Text": f'"{text}"', "X": x if i == 0 else f"btnNav{i-1}_{sid}.X + If(btnNav{i-1}_{sid}.Visible, btnNav{i-1}_{sid}.Width + 8, 0)", "Y": 52, "Width": w, "Height": 36, "Size": 10,
            "Fill": WHITE if cur else BRAND, "Color": BRAND if cur else WHITE, "HoverFill": WHITE, "HoverColor": BRAND,
            "BorderColor": WHITE, "BorderThickness": 1, "FontWeight": "FontWeight.Semibold" if cur else "FontWeight.Normal",
            "OnSelect": f"Navigate({target}, ScreenTransition.None)", "Visible": vis,
            "AccessibleLabel": f'"Go to {text}"' + (' & " (current page)"' if cur else ""),
            "RadiusTopLeft": 4, "RadiusTopRight": 4, "RadiusBottomLeft": 4, "RadiusBottomRight": 4}))
        x += w + 8
    return kids


def screen(sid, title, children, onvisible=None):
    lines = ["Screens:", f"  {sid}:", "    Properties:", f"      Fill: ={BG}"]
    if onvisible:
        val = fx(onvisible)
        if val.startswith("|-"):
            ls = val.split("\n")
            lines.append(f"      OnVisible: {ls[0]}")
            lines += ["      " + l for l in ls[1:]]
        else:
            lines.append(f"      OnVisible: {val}")
    lines += ["      Width: =App.Width", "      Height: =Max(App.Height, 480)"]
    lines.append("    Children:")
    for c in responsive.responsive_children(sid, header(sid, title), children, RESP.get(sid, {})):
        lines.append(textwrap.indent(c, "      "))
    return "\n".join(lines) + "\n"


# reading order for the one-column phone layout: x positions that start a new column,
# and controls that must come first or last
RESP = {
    "scrHome": {"splits": (860,)},
    "scrSubmit": {"splits": (690,), "last": ("lblSubmitErr", "btnSubmitIdea", "btnSubmitCancel")},
    "scrMyRequests": {"splits": (595,)},
    "scrTriage": {"splits": (435, 695)},
    "scrPipeline": {"splits": (250, 785)},
    "scrBenefits": {"splits": (410, 870)},
    "scrSettings": {"splits": (670,)},
}


STATUS_PLAIN = '''Switch(ThisItem.Stage,
 "Submitted", "Received: waiting for review",
 "Scoping", "Being assessed by the AI Foundry",
 "Waiting for requester", "Waiting for you: please answer our question",
 "Backlog", "Approved: waiting to start",
 "In build", "Being built",
 "Business testing", "Being tested by your team",
 "Live", "Live and in use",
 "Benefits review", "Live: benefits being checked",
 "Deferred", "On hold: we will look at it again later",
 "Closed", "Closed: " & ThisItem.Outcome,
 ThisItem.Stage)'''

# Home screen
ROLES = '''Table(
 {Role: "Requester", Person: "Alex Morgan", Email: "alex.morgan@example.ac.uk", Does: "Submit ideas and see what happened to them"},
 {Role: "Digital Project Manager", Person: "Sam Taylor", Email: "sam.taylor@example.ac.uk", Does: "Assess, decide, run the pipeline and record benefits"},
 {Role: "AI Foundry Engineer", Person: "Jordan Lee", Email: "jordan.lee@example.ac.uk", Does: "See allocated work and record progress"},
 {Role: "Governance", Person: "Finance and Infrastructure Panel", Email: "panel@example.ac.uk", Does: "Read the summary dashboard"},
 {Role: "Admin", Person: "Foundry Admin", Email: "admin@example.ac.uk", Does: "Change stages, criteria weights and settings"})'''

home_onvis = '''=If(IsBlank(varRole), Set(varRole, "Requester"); Set(varUserName, "Alex Morgan"); Set(varUserEmail, "alex.morgan@example.ac.uk"));
Set(varStuckDays, LookUp(AIF_Settings, SettingValue = "StuckDays").Weight);
Set(varRate, LookUp(AIF_Settings, SettingValue = "HourlyRate").Weight);
ClearCollect(colStages, Sort(Filter(AIF_Settings, SettingType = "Stage"), SortOrder));
ClearCollect(colCriteria, Sort(Filter(AIF_Settings, SettingType = "Criterion"), SortOrder));
ClearCollect(colAreas, ForAll(Sort(Filter(AIF_Settings, SettingType = "BusinessArea"), SortOrder), {Value: Title}));
ClearCollect(colCategories, ForAll(Sort(Filter(AIF_Settings, SettingType = "Category"), SortOrder), {Value: Title}));
ClearCollect(colBenefitCats, ForAll(Sort(Filter(AIF_Settings, SettingType = "BenefitCategory"), SortOrder), {Value: Title}));
ClearCollect(colOutcomes, ForAll(Sort(Filter(AIF_Settings, SettingType = "Outcome"), SortOrder), {Value: Title}))'''

home_children = [
    label("lblIntro", '"Use this hub to raise an idea for the AI Foundry, follow what happens to it, and (for the Foundry team) assess, track and report the benefits of each opportunity. In real use your role would come from your LSBU Microsoft 365 sign-in. For this prototype, choose a role below to see the app from that person\'s point of view."',
          24, 150, 820, 90, size=11, color=MUTED, extra={"AutoHeight": "false"}),
    label("lblRoleHead", '"Choose who you are (prototype only)"', 24, 248, 600, 32, size=13, bold=True),
    ctrl("galRoles", "Gallery", {"Items": ROLES, "X": 24, "Y": 286, "Width": 820, "Height": 400, "TemplateSize": 76,
                                  "TemplatePadding": 4, "AccessibleLabel": '"Roles you can view the prototype as"',
                                  "OnSelect": 'Set(varRole, ThisItem.Role); Set(varUserName, ThisItem.Person); Set(varUserEmail, ThisItem.Email)'},
         children=[
             rect("recRoleCard", 0, 0, "Parent.TemplateWidth", 70, "If(ThisItem.Role = varRole, RGBA(235, 243, 252, 1), " + WHITE + ")",
                  extra={"BorderColor": "If(ThisItem.Role = varRole, " + BRAND + ", " + BORDER + ")", "BorderThickness": 2}),
             label("lblRoleName", 'ThisItem.Role & If(ThisItem.Role = varRole, "  (selected)", "")', 16, 6, 520, 30, size=12, bold=True),
             label("lblRoleDoes", 'ThisItem.Person & ": " & ThisItem.Does', 16, 36, 600, 28, size=10, color=MUTED),
             button("btnPickRole", 'If(ThisItem.Role = varRole, "Selected", "View as this role")', 640, 16, 160, 38,
                    'Set(varRole, ThisItem.Role); Set(varUserName, ThisItem.Person); Set(varUserEmail, ThisItem.Email)',
                    extra={"AccessibleLabel": '"View the app as " & ThisItem.Role'}),
         ], variant="Vertical"),
    rect("recStart", 870, 150, 470, 300, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    label("lblStartHead", '"What would you like to do?"', 890, 160, 430, 32, size=13, bold=True),
    button("btnHomeSubmit", '"Submit an idea"', 890, 205, 430, 44, "Navigate(scrSubmit, ScreenTransition.None)"),
    button("btnHomeMy", '"See my requests"', 890, 259, 430, 44, "Navigate(scrMyRequests, ScreenTransition.None)", primary=False),
    button("btnHomeTriage", '"Open the triage queue"', 890, 313, 430, 44, "Navigate(scrTriage, ScreenTransition.None)", primary=False,
           extra={"Visible": ROLE_CAN["triage"]}),
    button("btnHomeDash", '"Open the governance dashboard"', 890, 'If(btnHomeTriage.Visible, 367, 313)', 430, 44, "Navigate(scrDashboard, ScreenTransition.None)", primary=False,
           extra={"Visible": ROLE_CAN["dashboard"]}),
    label("lblHomeNote", '"Prototype built for the LSBU AI Foundry by Team L07 (CSI_6_ICT). Data is invented test data. Notifications are sent by Power Automate to a test mailbox only."',
          870, 470, 470, 80, size=9, color=MUTED),
]

# Submit screen
dup_items = '''With({w: Filter(Split(Lower(txtIdeaTitle.Text & " " & txtProblem.Text), " "), Len(Value) >= 6)},
 If(CountRows(w) = 0, Blank(),
  FirstN(Filter(AIF_Opportunities, CountRows(Filter(w, Value in Lower(Title & " " & Problem))) >= 2), 3)))'''

submit_onselect = '''=If(
 Len(Trim(txtIdeaTitle.Text)) < 5 || Len(Trim(txtProblem.Text)) < 20 || IsBlank(ddArea.Selected.Value),
  Set(varSubmitErr, "Please give your idea a short name, describe the problem in at least one sentence, and choose the team it affects."),
 !IsBlank(txtFreq.Text) && !IsNumeric(txtFreq.Text) || !IsBlank(txtPeople.Text) && !IsNumeric(txtPeople.Text) || !IsBlank(txtHours.Text) && !IsNumeric(txtHours.Text),
  Set(varSubmitErr, "How often, how many people and how long must be numbers, for example 4 or 0.5. You can leave them blank if you are not sure."),
 Set(varSubmitErr, "");
 Set(varNewRef, "AIF-" & Text(Max(AIF_Opportunities, Value(Right(OppRef, 4))) + 1, "0000"));
 Patch(AIF_Opportunities, Defaults(AIF_Opportunities), {
  Title: Trim(txtIdeaTitle.Text), OppRef: varNewRef, Problem: txtProblem.Text, WhoHasIt: txtWho.Text,
  BusinessArea: ddArea.Selected.Value, TimesPerMonth: Value(txtFreq.Text), PeopleInvolved: Value(txtPeople.Text),
  HoursPerTask: Value(txtHours.Text), CurrentTools: txtTools.Text, PersonalData: chkPersonal.Value,
  FinancialData: chkFinancial.Value, Sensitive: chkSensitive.Value, BusinessOwner: txtOwner.Text, OwnerTested: false,
  Source: "Request", Category: "Not yet assigned", Stage: "Submitted", Outcome: "Open",
  RequesterName: varUserName, RequesterEmail: varUserEmail, StageChanged: Now(), SubmittedOn: Now(),
  DPIAStatus: If(chkPersonal.Value, "Required", "Not needed")});
 Patch(AIF_DecisionLog, Defaults(AIF_DecisionLog), {Title: varNewRef, OppRef: varNewRef, ActionType: "Submitted", FromStage: "",
  ToStage: "Submitted", Reason: "Opportunity submitted through the Digital Front Door", ByName: varUserName, ByRole: varRole, ActionAt: Now()});
 Patch(AIF_Notifications, Defaults(AIF_Notifications), {Title: varNewRef & ": we have received your idea", OppRef: varNewRef,
  ToName: varUserName, ToEmail: varUserEmail, SentAt: Now(), Channel: "Email (Power Automate)",
  Message: "Thank you. Your idea """ & Trim(txtIdeaTitle.Text) & """ has been received with reference " & varNewRef & ". The AI Foundry will review it and tell you the decision and the reason. You can follow it in My requests."});
 Set(varLastTitle, Trim(txtIdeaTitle.Text));
 Reset(txtIdeaTitle); Reset(txtProblem); Reset(txtWho); Reset(ddArea); Reset(txtFreq); Reset(txtPeople); Reset(txtHours);
 Reset(txtTools); Reset(chkPersonal); Reset(chkFinancial); Reset(chkSensitive); Reset(txtOwner);
 Navigate(scrConfirm, ScreenTransition.None)
)'''

def q(name, text, x, y, w=600):
    return label(name, text, x, y, w, 26, size=11, bold=True)

submit_children = [
    label("lblSubmitIntro", '"Tell us about a task that takes too long, a spreadsheet that causes problems or a form that could be easier. Describe the problem, not the solution. Fields marked * are required. This takes about 3 minutes."',
          24, 140, 820, 50, size=10, color=MUTED),
    q("lblQ1", '"Give your idea a short name *"', 24, 196), textinput("txtIdeaTitle", 24, 222, 640, 36, '"For example: Leaver forms typed in four times"', '"Give your idea a short name, required"'),
    q("lblQ2", '"What is the problem, and who has it? *"', 24, 266),
    textinput("txtProblem", 24, 292, 640, 80, '"Describe what happens today and what goes wrong, in your own words"', '"What is the problem, required"', extra={"Mode": "TextMode.MultiLine"}),
    q("lblQ3", '"Which team or department does it affect? *"', 24, 380),
    ctrl("ddArea", "Classic/DropDown", {"Items": "colAreas", "X": 24, "Y": 406, "Width": 320, "Height": 36, "AccessibleLabel": '"Team or department affected, required"',
                                         "Default": '""', "AllowEmptySelection": "true"}),
    q("lblQ3b", '"Who does the task? (optional)"', 360, 380, 300), textinput("txtWho", 360, 406, 304, 36, '"For example: line managers"', '"Who does the task"'),
    q("lblQ4", '"Times a month"', 24, 450, 220), textinput("txtFreq", 24, 476, 200, 36, '"e.g. 12"', '"How many times a month the task happens"'),
    q("lblQ5", '"People who do it"', 260, 450, 180), textinput("txtPeople", 260, 476, 160, 36, '"e.g. 3"', '"How many people do the task"'),
    q("lblQ6", '"Hours each time"', 450, 450, 200), textinput("txtHours", 450, 476, 160, 36, '"e.g. 0.5"', '"Roughly how many hours it takes each time"'),
    q("lblQ7", '"Which tools, spreadsheets or systems do you use now? (optional)"', 24, 520, 640), textinput("txtTools", 24, 546, 640, 36, '"For example: Excel, email, a Word form"', '"Tools used now"'),
    q("lblQ8", '"Does it involve any of these?"', 700, 196, 600),
    ctrl("chkPersonal", "Classic/CheckBox", {"Text": '"Personal information about staff or students"', "X": 700, "Y": 224, "Width": 620, "Height": 36, "Size": 11}),
    ctrl("chkFinancial", "Classic/CheckBox", {"Text": '"Financial information"', "X": 700, "Y": 262, "Width": 620, "Height": 36, "Size": 11}),
    ctrl("chkSensitive", "Classic/CheckBox", {"Text": '"Confidential or sensitive details (only the Foundry team will see it)"', "X": 700, "Y": 300, "Width": 620, "Height": 36, "Size": 11}),
    label("lblDataNote", 'If(chkPersonal.Value || chkFinancial.Value, "Thank you. Because this involves personal or financial information, the Foundry will complete a data protection check before anything is built.", "")',
          700, 338, 620, 44, size=10, color=MUTED),
    q("lblQ9", '"Who in your team could own and test a solution? (optional)"', 700, 380, 620), textinput("txtOwner", 700, 406, 620, 36, '"Name or role"', '"Who could own and test a solution"'),
    rect("recDup", 700, 452, 620, 132, "If(CountRows(galDup.AllItems) > 0, " + AMBER_BG + ", " + BG + ")"),
    label("lblDupHead", 'If(CountRows(galDup.AllItems) > 0, "Similar ideas already recorded. Is yours one of these?", "We check for similar ideas as you type.")', 712, 456, 600, 26, size=10, bold=True),
    ctrl("galDup", "Gallery", {"Items": dup_items, "X": 712, "Y": 482, "Width": 600, "Height": 100, "TemplateSize": 30, "TemplatePadding": 0,
                                "AccessibleLabel": '"Similar ideas already recorded"'},
         children=[label("lblDupItem", 'ThisItem.OppRef & ": " & ThisItem.Title & " (" & ThisItem.Stage & ")"', 0, 0, 590, 28, size=10)], variant="Vertical"),
    label("lblSubmitErr", "varSubmitErr", 24, 594, 640, 44, size=11, bold=True, color=RED, extra={"Visible": "!IsBlank(varSubmitErr)"}),
    button("btnSubmitIdea", '"Submit my idea"', 24, 646, 220, 44, submit_onselect, extra={"AccessibleLabel": '"Submit my idea"'}),
    button("btnSubmitCancel", '"Cancel"', 260, 646, 140, 44, 'Set(varSubmitErr, ""); Reset(txtIdeaTitle); Reset(txtProblem); Reset(txtWho); Reset(ddArea); Reset(txtFreq); Reset(txtPeople); Reset(txtHours); Reset(txtTools); Reset(chkPersonal); Reset(chkFinancial); Reset(chkSensitive); Reset(txtOwner); Navigate(scrHome, ScreenTransition.None)', primary=False),
]

# Confirm screen
confirm_children = [
    rect("recConf", 24, 150, 900, 380, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    label("lblConfIcon", '"Received"', 48, 170, 300, 30, size=12, bold=True, color=GREEN),
    label("lblConfRef", '"Your reference is " & varNewRef', 48, 204, 860, 44, size=20, bold=True),
    label("lblConfTitle", '"Idea: " & varLastTitle', 48, 252, 860, 30, size=11, color=MUTED),
    label("lblConfNext", '"What happens next"', 48, 292, 860, 30, size=13, bold=True),
    label("lblConfSteps", '"1. We have sent you a message to confirm we received it.\n2. The Digital Project Manager will review it and may ask you a question. If so, you will see it in My requests and can answer under the same reference.\n3. You will get a message with the decision and the reason.\n4. You can check where your idea is at any time in My requests."',
          48, 324, 860, 130, size=11, extra={"AutoHeight": "false"}),
    button("btnConfMy", '"Go to My requests"', 48, 462, 240, 44, "Navigate(scrMyRequests, ScreenTransition.None)"),
    button("btnConfAnother", '"Submit another idea"', 304, 462, 240, 44, "Navigate(scrSubmit, ScreenTransition.None)", primary=False),
]

# My requests screen
my_items = 'SortByColumns(Filter(AIF_Opportunities, RequesterEmail = varUserEmail), "SubmittedOn", SortOrder.Descending)'
reply_onselect = '''=If(Len(Trim(txtReply.Text)) < 5, Notify("Please type your answer first.", NotificationType.Warning),
 With({o: galMy.Selected},
  Patch(AIF_Opportunities, LookUp(AIF_Opportunities, ID = o.ID), {RequesterReply: txtReply.Text, Stage: "Scoping", StageChanged: Now()});
  Patch(AIF_DecisionLog, Defaults(AIF_DecisionLog), {Title: o.OppRef, OppRef: o.OppRef, ActionType: "Requester replied", FromStage: o.Stage,
   ToStage: "Scoping", Reason: txtReply.Text, ByName: varUserName, ByRole: varRole, ActionAt: Now()});
  Patch(AIF_Notifications, Defaults(AIF_Notifications), {Title: o.OppRef & ": requester has replied", OppRef: o.OppRef, ToName: "Digital Project Manager",
   ToEmail: "sam.taylor@example.ac.uk", SentAt: Now(), Channel: "Email (Power Automate)", Message: o.RequesterName & " has answered your question about " & o.OppRef & ". The idea is back in Scoping."});
  Reset(txtReply); Notify("Thank you. Your answer has been sent and your idea is back with the Foundry.", NotificationType.Success)))'''

my_children = [
    label("lblMyIntro", '"Every idea you have submitted, with its status in plain words. Select one to see the decision, the reason and its history."', 24, 140, 600, 44, size=10, color=MUTED),
    ctrl("galMy", "Gallery", {"Items": my_items, "X": 24, "Y": 190, "Width": 560, "Height": 560, "TemplateSize": 92, "TemplatePadding": 4,
                               "AccessibleLabel": '"Your requests"'},
         children=[
             rect("recMyCard", 0, 0, "Parent.TemplateWidth", 86, "If(ThisItem.IsSelected, RGBA(235, 243, 252, 1), " + WHITE + ")",
                  extra={"BorderColor": "If(ThisItem.IsSelected, " + BRAND + ", " + BORDER + ")", "BorderThickness": 1}),
             label("lblMyRef", 'ThisItem.OppRef & "   " & Text(ThisItem.SubmittedOn, "dd mmm yyyy")', 12, 4, 400, 24, size=10, color=MUTED),
             label("lblMyTitle", "ThisItem.Title", 12, 26, 520, 28, size=11, bold=True),
             label("lblMyStatus", STATUS_PLAIN, 12, 54, 520, 26, size=10,
                   color='If(ThisItem.Stage = "Waiting for requester", ' + RED + ', ' + BRAND + ')'),
         ], variant="Vertical"),
    rect("recMyDetail", 600, 140, 740, 610, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    label("lblMyDTitle", 'If(IsBlank(galMy.Selected.OppRef), "You have not submitted any ideas yet.", galMy.Selected.OppRef & ": " & galMy.Selected.Title)', 616, 148, 710, 34, size=13, bold=True),
    label("lblMyDStatusH", '"Where it is now"', 616, 186, 300, 24, size=10, bold=True, color=MUTED),
    label("lblMyDStatus", STATUS_PLAIN.replace("ThisItem", "galMy.Selected"), 616, 208, 710, 30, size=12, bold=True, color=BRAND),
    label("lblMyDNextH", '"What happens next"', 616, 240, 300, 24, size=10, bold=True, color=MUTED),
    label("lblMyDNext", '''Switch(galMy.Selected.Stage,
 "Submitted", "The Digital Project Manager will review your idea, usually within 5 working days.",
 "Scoping", "We are assessing your idea against the Foundry's five criteria. You will hear the decision and the reason.",
 "Waiting for requester", "We need a little more information from you. Please answer the question below.",
 "Backlog", "Your idea has been approved and is waiting for an engineer to start work.",
 "In build", "An AI Foundry engineer is building the solution.",
 "Business testing", "The solution is being tested by the person who will own it in your team.",
 "Live", "The solution is live. Your business owner is your first point of contact for support.",
 "Benefits review", "The solution is live and we are checking the benefits it has delivered.",
 "Deferred", "We think this is worth doing, but not yet. We will look at it again and tell you.",
 "Closed", "This idea is closed. The reason is shown below.", "")''', 616, 262, 710, 46, size=10),
    label("lblMyDDecH", '"Decision and reason"', 616, 310, 300, 24, size=10, bold=True, color=MUTED),
    label("lblMyDDec", 'If(IsBlank(galMy.Selected.DecisionReason), "No decision yet.", galMy.Selected.Outcome & ": " & galMy.Selected.DecisionReason)', 616, 332, 710, 56, size=10),
    rect("recAsk", 616, 392, 710, 130, AMBER_BG, extra={"Visible": 'galMy.Selected.Stage = "Waiting for requester"'}),
    label("lblAsk", '"Our question: " & galMy.Selected.InfoRequest', 628, 396, 690, 46, size=10, bold=True, extra={"Visible": 'galMy.Selected.Stage = "Waiting for requester"'}),
    textinput("txtReply", 628, 444, 520, 70, '"Type your answer here"', '"Your answer to the Foundry question"', extra={"Mode": "TextMode.MultiLine", "Visible": 'galMy.Selected.Stage = "Waiting for requester"'}),
    button("btnReply", '"Send answer"', 1160, 456, 150, 44, reply_onselect, extra={"Visible": 'galMy.Selected.Stage = "Waiting for requester"'}),
    label("lblMyHistH", '"History"', 616, 528, 300, 24, size=10, bold=True, color=MUTED),
    ctrl("galMyHist", "Gallery", {"Items": 'SortByColumns(Filter(AIF_DecisionLog, OppRef = galMy.Selected.OppRef), "ActionAt", SortOrder.Ascending)',
                                   "X": 616, "Y": 552, "Width": 710, "Height": 190, "TemplateSize": 44, "TemplatePadding": 0, "AccessibleLabel": '"History of this request"'},
         children=[label("lblHistLine", 'Text(ThisItem.ActionAt, "dd mmm yyyy") & "  " & ThisItem.ActionType & If(IsBlank(ThisItem.ToStage), "", " (now: " & ThisItem.ToStage & ")")', 0, 0, 690, 22, size=10, bold=True),
                   label("lblHistBy", '"By " & ThisItem.ByName & " (" & ThisItem.ByRole & ")"', 0, 20, 690, 20, size=9, color=MUTED)], variant="Vertical"),
]

# Triage screen
score_formula = '''With({c: colCriteria},
 Round(Sum(c, Weight * If(Direction = "Lower is better", 6 - Switch(SettingValue, "StrategicAlignment", sldSA.Value, "BenefitPotential", sldBP.Value, "Complexity", sldCX.Value, "ResourceRequirements", sldRR.Value, sldSV.Value),
  Switch(SettingValue, "StrategicAlignment", sldSA.Value, "BenefitPotential", sldBP.Value, "Complexity", sldCX.Value, "ResourceRequirements", sldRR.Value, sldSV.Value)) / 5) / (Sum(c, Weight) / 100), 0))'''

est_hours = 'Round(Max(0, galTriage.Selected.HoursPerTask - Value(txtHoursAfter.Text)) * galTriage.Selected.TimesPerMonth * 12 * galTriage.Selected.PeopleInvolved, 0)'

decide_onselect = '''=If(IsBlank(galTriage.Selected.OppRef), Notify("Select an opportunity first.", NotificationType.Warning),
 IsBlank(ddOutcome.Selected.Value) || Len(Trim(txtReason.Text)) < 10,
  Set(varTriageErr, "Choose an outcome and give a reason of at least 10 characters. The reason is shared with the requester."),
 ddOutcome.Selected.Value = "Duplicate" && IsBlank(txtDupOf.Text), Set(varTriageErr, "Enter the reference of the original idea, for example AIF-0002."),
 Set(varTriageErr, "");
 With({o: galTriage.Selected, out: ddOutcome.Selected.Value, sc: Value(lblScoreNum.Text)},
  With({newStage: Switch(out, "Take forward", "Backlog", "Need more information", "Waiting for requester", "Defer", "Deferred", "Closed"),
        newOutcome: Switch(out, "Take forward", "Taken forward", "Defer", "Deferred", "Decline", "Declined", "Redirect", "Redirected", out)},
   Patch(AIF_Assessments, Defaults(AIF_Assessments), {Title: o.OppRef, OppRef: o.OppRef, StrategicAlignment: sldSA.Value, BenefitPotential: sldBP.Value,
    Complexity: sldCX.Value, ResourceRequirements: sldRR.Value, SpeedToValue: sldSV.Value, WeightedScore: sc, Notes: txtReason.Text,
    AssessedBy: varUserName, AssessedOn: Now()});
   Patch(AIF_Opportunities, LookUp(AIF_Opportunities, ID = o.ID), {Stage: newStage, Outcome: newOutcome, DecisionReason: txtReason.Text,
    Category: ddCategory.Selected.Value, WeightedScore: sc, StageChanged: Now(), DuplicateOf: txtDupOf.Text, DPIAStatus: ddDPIA.Selected.Value,
    InfoRequest: If(out = "Need more information", txtReason.Text, o.InfoRequest)});
   Patch(AIF_DecisionLog, Defaults(AIF_DecisionLog), {Title: o.OppRef, OppRef: o.OppRef, ActionType: "Decision: " & newOutcome, FromStage: o.Stage,
    ToStage: newStage, Reason: txtReason.Text, ByName: varUserName, ByRole: varRole, ActionAt: Now()});
   Patch(AIF_Notifications, Defaults(AIF_Notifications), {Title: o.OppRef & ": decision on your idea", OppRef: o.OppRef, ToName: o.RequesterName,
    ToEmail: o.RequesterEmail, SentAt: Now(), Channel: "Email (Power Automate)",
    Message: "Decision on " & o.OppRef & ": " & newOutcome & ". Reason: " & txtReason.Text & If(out = "Need more information", " Please answer in My requests under the same reference.", "")});
   If(out = "Take forward" && Value(lblEstHoursNum.Text) > 0,
    Patch(AIF_Benefits, Defaults(AIF_Benefits), {Title: o.OppRef, OppRef: o.OppRef, Category: "Efficiency", BenefitType: "Estimated", BusinessArea: o.BusinessArea,
     HoursBefore: o.HoursPerTask, HoursAfter: Value(txtHoursAfter.Text), TimesPerMonth: o.TimesPerMonth, People: o.PeopleInvolved,
     HoursPerYear: Value(lblEstHoursNum.Text), PoundsPerYear: 0, Description: "Staff time saved per year (estimate at assessment)",
     Baseline: "(" & o.HoursPerTask & " - " & txtHoursAfter.Text & ") hours x " & o.TimesPerMonth & " times a month x 12 months x " & o.PeopleInvolved & " people",
     RecordedBy: varUserName, RecordedOn: Now()}));
   Notify(o.OppRef & ": decision recorded and the requester has been told.", NotificationType.Success);
   Reset(txtReason); Reset(ddOutcome); Reset(txtDupOf); Reset(txtHoursAfter); Reset(galTriage))))'''

scoping_onselect = '''=With({o: galTriage.Selected},
 Patch(AIF_Opportunities, LookUp(AIF_Opportunities, ID = o.ID), {Stage: "Scoping", StageChanged: Now()});
 Patch(AIF_DecisionLog, Defaults(AIF_DecisionLog), {Title: o.OppRef, OppRef: o.OppRef, ActionType: "Started scoping", FromStage: o.Stage,
  ToStage: "Scoping", Reason: "Digital Project Manager is clarifying the problem with the requester", ByName: varUserName, ByRole: varRole, ActionAt: Now()});
 Notify(o.OppRef & " moved to Scoping.", NotificationType.Success))'''

def slider_block(key, label_text, help_text, y):
    return [label(f"lblC_{key}", f'"{label_text}"', 700, y, 300, 24, size=10, bold=True),
            label(f"lblH_{key}", f'"{help_text}"', 1010, y, 330, 24, size=9, color=MUTED),
            ctrl(f"sld{key}", "Classic/Slider", {"X": 700, "Y": y + 22, "Width": 520, "Height": 36, "Min": 1, "Max": 5, "Default": 3,
                                                  "AccessibleLabel": f'"{label_text}, score 1 to 5"', "ShowValue": "true"}),
            label(f"lblV_{key}", f'sld{key}.Value & " of 5"', 1232, y + 26, 100, 28, size=10, bold=True)]

triage_children = [
    label("lblTriIntro", '"New and scoping ideas, oldest first. Personal or financial data and sensitive ideas are flagged in words."', 24, 140, 400, 30, size=9, color=MUTED),
    ctrl("galTriage", "Gallery", {"Items": 'SortByColumns(Filter(AIF_Opportunities, Stage = "Submitted" || Stage = "Scoping" || Stage = "Waiting for requester"), "SubmittedOn", SortOrder.Ascending)',
                                   "X": 24, "Y": 170, "Width": 400, "Height": 580, "TemplateSize": 96, "TemplatePadding": 4, "AccessibleLabel": '"Triage queue"',
                                   "OnSelect": 'Reset(sldSA); Reset(sldBP); Reset(sldCX); Reset(sldRR); Reset(sldSV); Reset(txtHoursAfter); Reset(txtReason); Reset(ddOutcome); Reset(txtDupOf); Set(varTriageErr, "")'},
         children=[
             rect("recTriCard", 0, 0, "Parent.TemplateWidth", 90, "If(ThisItem.IsSelected, RGBA(235, 243, 252, 1), " + WHITE + ")",
                  extra={"BorderColor": "If(ThisItem.IsSelected, " + BRAND + ", " + BORDER + ")", "BorderThickness": 1}),
             label("lblTriRef", 'ThisItem.OppRef & "  |  " & ThisItem.Stage & "  |  " & "submitted " & DateDiff(ThisItem.SubmittedOn, Now(), TimeUnit.Days) & " days ago"', 10, 4, 370, 22, size=9, color=MUTED),
             label("lblTriTitle", "ThisItem.Title", 10, 24, 370, 40, size=10, bold=True, extra={"AutoHeight": "false"}),
             label("lblTriFlags", 'ThisItem.BusinessArea & If(ThisItem.PersonalData, "  |  Personal data", "") & If(ThisItem.FinancialData, "  |  Financial data", "") & If(ThisItem.Sensitive, "  |  Sensitive", "") & If(ThisItem.Source = "Hackathon", "  |  Hackathon", "")',
                   10, 64, 370, 22, size=9, color=RED),
         ], variant="Vertical"),
    rect("recTriDetail", 440, 140, 900, 620, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    label("lblTD1", 'galTriage.Selected.OppRef & ": " & galTriage.Selected.Title', 452, 146, 640, 30, size=12, bold=True),
    button("btnStartScoping", '"Start scoping"', 1150, 146, 180, 34, scoping_onselect, primary=False, extra={"Visible": 'galTriage.Selected.Stage = "Submitted"'}),
    label("lblTD2", '"Problem: " & galTriage.Selected.Problem', 452, 180, 236, 150, size=9, extra={"AutoHeight": "false", "VerticalAlign": "VerticalAlign.Top"}),
    label("lblTD3", '"Team: " & galTriage.Selected.BusinessArea & "\nWho: " & galTriage.Selected.WhoHasIt & "\nHow often: " & galTriage.Selected.TimesPerMonth & " a month\nPeople: " & galTriage.Selected.PeopleInvolved & "\nHours each time: " & galTriage.Selected.HoursPerTask & "\nTools now: " & galTriage.Selected.CurrentTools & "\nRequester: " & galTriage.Selected.RequesterName & If(IsBlank(galTriage.Selected.RequesterReply), "", "\nRequester reply: " & galTriage.Selected.RequesterReply)',
          452, 330, 236, 270, size=9, extra={"AutoHeight": "false", "VerticalAlign": "VerticalAlign.Top"}),
    label("lblCritHead", '"Assess against the five criteria (1 low, 5 high)"', 700, 180, 630, 24, size=11, bold=True),
] + slider_block("SA", "Strategic alignment", "Fits the Foundry and PID aims", 206) \
  + slider_block("BP", "Benefit potential", "Time or money saved, used often", 266) \
  + slider_block("CX", "Complexity", "Higher means harder, lowers priority", 326) \
  + slider_block("RR", "Resource requirements", "Higher means more effort, lowers priority", 386) \
  + slider_block("SV", "Speed to value", "Higher means results sooner", 446) + [
    label("lblScoreNum", score_formula, 1400, 0, 10, 10, size=9, extra={"Visible": "false"}),
    label("lblScore", '"Weighted score: " & lblScoreNum.Text & " out of 100  (" & If(Value(lblScoreNum.Text) >= 70, "strong candidate", Value(lblScoreNum.Text) >= 50, "worth considering", "weak candidate") & "). The score guides the decision; a person makes it."',
          700, 508, 630, 44, size=10, bold=True, color=BRAND),
    label("lblEstHead", '"Estimated time saving: hours each time after the change"', 452, 600, 236, 40, size=9, bold=True),
    textinput("txtHoursAfter", 452, 640, 110, 34, '"e.g. 0.1"', '"Hours each time after the change"'),
    label("lblEstHoursNum", est_hours, 1400, 0, 10, 10, size=9, extra={"Visible": "false"}),
    label("lblEstHours", 'If(IsBlank(txtHoursAfter.Text), "Enter the hours after the change to see the estimate.", "= " & Text(Value(lblEstHoursNum.Text), "#,##0") & " hours a year (about £" & Text(Value(lblEstHoursNum.Text) * varRate, "#,##0") & ")")', 452, 676, 236, 44, size=9, color=MUTED),
    label("lblCatL", '"Category"', 700, 556, 150, 22, size=9, bold=True),
    ctrl("ddCategory", "Classic/DropDown", {"Items": "colCategories", "X": 700, "Y": 578, "Width": 200, "Height": 34, "AccessibleLabel": '"Category"',
                                             "Default": "galTriage.Selected.Category"}),
    label("lblOutL", '"Outcome"', 910, 556, 150, 22, size=9, bold=True),
    ctrl("ddOutcome", "Classic/DropDown", {"Items": "colOutcomes", "X": 910, "Y": 578, "Width": 210, "Height": 34, "AccessibleLabel": '"Decision outcome"',
                                            "Default": '""', "AllowEmptySelection": "true"}),
    label("lblDpiaL", '"Data protection check"', 1130, 556, 200, 22, size=9, bold=True),
    ctrl("ddDPIA", "Classic/DropDown", {"Items": '["Not needed", "Required", "Complete"]', "X": 1130, "Y": 578, "Width": 200, "Height": 34,
                                         "AccessibleLabel": '"Data protection check status"', "Default": "galTriage.Selected.DPIAStatus"}),
    textinput("txtReason", 700, 618, 420, 62, '"Reason (shared with the requester). For more information, type the question to ask."', '"Reason for the decision"', extra={"Mode": "TextMode.MultiLine"}),
    textinput("txtDupOf", 1130, 618, 200, 34, '"Original ref, e.g. AIF-0002"', '"Reference of the original idea if this is a duplicate"', extra={"Visible": 'ddOutcome.Selected.Value = "Duplicate"'}),
    label("lblTriErr", "varTriageErr", 700, 682, 430, 40, size=9, bold=True, color=RED, extra={"Visible": "!IsBlank(varTriageErr)"}),
    button("btnDecide", '"Record decision"', 1130, 700, 200, 44, decide_onselect),
]

# Pipeline screen
pipe_stages = '["Backlog", "In build", "Business testing", "Live", "Benefits review", "Deferred", "Waiting for requester"]'
move_onselect = '''=With({o: galPipe.Selected, nxt: Switch(galPipe.Selected.Stage, "Backlog", "In build", "In build", "Business testing", "Business testing", "Live", "Live", "Benefits review", "Benefits review", "Closed", "")},
 If(IsBlank(nxt), Notify("This item cannot move forward from here.", NotificationType.Warning),
  nxt = "In build" && o.PersonalData && o.DPIAStatus <> "Complete", Set(varPipeErr, "Blocked: this idea uses personal data, so the data protection check must be Complete before build."),
  nxt = "In build" && IsBlank(txtEngineer.Text), Set(varPipeErr, "Blocked: assign an AI Foundry Engineer before build starts."),
  nxt = "Live" && (IsBlank(txtBizOwner.Text) || !chkTested.Value), Set(varPipeErr, "Blocked: nothing goes live without a named business owner who has tested it."),
  Set(varPipeErr, "");
  Patch(AIF_Opportunities, LookUp(AIF_Opportunities, ID = o.ID), {Stage: nxt, StageChanged: Now(), AssignedEngineer: txtEngineer.Text,
   BusinessOwner: txtBizOwner.Text, OwnerTested: chkTested.Value, DPIAStatus: ddPipeDPIA.Selected.Value, Outcome: If(nxt = "Closed", "Delivered", o.Outcome)});
  Patch(AIF_DecisionLog, Defaults(AIF_DecisionLog), {Title: o.OppRef, OppRef: o.OppRef, ActionType: "Stage change", FromStage: o.Stage, ToStage: nxt,
   Reason: "Moved on the pipeline board", ByName: varUserName, ByRole: varRole, ActionAt: Now()});
  If(nxt = "Live", Patch(AIF_Notifications, Defaults(AIF_Notifications), {Title: o.OppRef & ": your solution is live", OppRef: o.OppRef,
   ToName: o.RequesterName, ToEmail: o.RequesterEmail, SentAt: Now(), Channel: "Email (Power Automate)",
   Message: "Your solution for """ & o.Title & """ is now live. " & txtBizOwner.Text & " owns it and is your first point of contact for support."}));
  Notify(o.OppRef & " moved to " & nxt & ".", NotificationType.Success); Reset(galPipe)))'''

save_pipe = '''=With({o: galPipe.Selected},
 Patch(AIF_Opportunities, LookUp(AIF_Opportunities, ID = o.ID), {AssignedEngineer: txtEngineer.Text, BusinessOwner: txtBizOwner.Text,
  OwnerTested: chkTested.Value, DPIAStatus: ddPipeDPIA.Selected.Value});
 Patch(AIF_DecisionLog, Defaults(AIF_DecisionLog), {Title: o.OppRef, OppRef: o.OppRef, ActionType: "Details updated", FromStage: o.Stage, ToStage: o.Stage,
  Reason: "Engineer: " & txtEngineer.Text & "; business owner: " & txtBizOwner.Text & "; tested: " & If(chkTested.Value, "yes", "no") & "; data check: " & ddPipeDPIA.Selected.Value,
  ByName: varUserName, ByRole: varRole, ActionAt: Now()});
 Notify("Details saved for " & o.OppRef & ".", NotificationType.Success))'''

note_onselect = '''=If(Len(Trim(txtProgress.Text)) < 5, Notify("Type a progress note first.", NotificationType.Warning),
 With({o: galPipe.Selected},
  Patch(AIF_DecisionLog, Defaults(AIF_DecisionLog), {Title: o.OppRef, OppRef: o.OppRef, ActionType: "Progress note", FromStage: o.Stage, ToStage: o.Stage,
   Reason: txtProgress.Text, ByName: varUserName, ByRole: varRole, ActionAt: Now()});
  Reset(txtProgress); Notify("Progress note added.", NotificationType.Success)))'''

stuck = '(DateDiff(ThisItem.StageChanged, Now(), TimeUnit.Days) > varStuckDays && !(ThisItem.Stage in ["Live", "Benefits review", "Closed", "Deferred"]))'

pipe_children = [
    label("lblPipeIntro", '"Choose a stage to see what is in it. Items waiting longer than " & varStuckDays & " days are marked Stuck."', 24, 140, 480, 26, size=10, color=MUTED),
    ctrl("chkMine", "Classic/CheckBox", {"Text": '"Only work allocated to me"', "X": 520, "Y": 136, "Width": 260, "Height": 32, "Size": 10,
                                         "Default": 'varRole = "AI Foundry Engineer"', "OnCheck": 'Set(varPipeErr, ""); Reset(galPipe)', "OnUncheck": 'Set(varPipeErr, ""); Reset(galPipe)'}),
    ctrl("galStages", "Gallery", {"Items": pipe_stages, "X": 24, "Y": 172, "Width": 220, "Height": 420, "TemplateSize": 56, "TemplatePadding": 3,
                                   "AccessibleLabel": '"Pipeline stages"', "OnSelect": 'Set(varPipeErr, ""); Reset(galPipe)'},
         children=[
             rect("recStage", 0, 0, "Parent.TemplateWidth", 50, "If(ThisItem.IsSelected, " + BRAND + ", " + WHITE + ")", extra={"BorderColor": BORDER, "BorderThickness": 1}),
             label("lblStageName", 'ThisItem.Value & " (" & CountRows(Filter(AIF_Opportunities, Stage = ThisItem.Value)) & ")"', 10, 0, 200, 50, size=10, bold=True,
                   color="If(ThisItem.IsSelected, " + WHITE + ", " + TEXT + ")"),
         ], variant="Vertical"),
    ctrl("galPipe", "Gallery", {"Items": 'SortByColumns(Filter(AIF_Opportunities, Stage = galStages.Selected.Value && (!chkMine.Value || AssignedEngineer = varUserName)), "StageChanged", SortOrder.Ascending)',
                                 "X": 256, "Y": 172, "Width": 520, "Height": 580, "TemplateSize": 96, "TemplatePadding": 4, "AccessibleLabel": '"Opportunities in the selected stage"', "OnSelect": 'Set(varPipeErr, "")'},
         children=[
             rect("recPipeCard", 0, 0, "Parent.TemplateWidth", 90, "If(ThisItem.IsSelected, RGBA(235, 243, 252, 1), " + WHITE + ")",
                  extra={"BorderColor": "If(" + stuck + ", " + RED + ", If(ThisItem.IsSelected, " + BRAND + ", " + BORDER + "))", "BorderThickness": 2}),
             label("lblPipeRef", 'ThisItem.OppRef & "  |  " & ThisItem.BusinessArea & "  |  score " & Coalesce(ThisItem.WeightedScore, 0)', 10, 2, 490, 22, size=9, color=MUTED),
             label("lblPipeTitle", "ThisItem.Title", 10, 22, 490, 40, size=10, bold=True, extra={"AutoHeight": "false"}),
             label("lblPipeOwner", '"Engineer: " & Coalesce(ThisItem.AssignedEngineer, "not assigned") & "  |  " & DateDiff(ThisItem.StageChanged, Now(), TimeUnit.Days) & " days in stage" & If(' + stuck + ', "  |  STUCK", "")',
                   10, 64, 490, 22, size=9, bold=True, color="If(" + stuck + ", " + RED + ", " + TEXT + ")"),
         ], variant="Vertical"),
    rect("recPipeDetail", 790, 140, 550, 620, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    label("lblPD1", 'If(IsBlank(galPipe.Selected.OppRef), "No item selected", galPipe.Selected.OppRef & ": " & galPipe.Selected.Title)', 802, 146, 528, 50, size=11, bold=True, extra={"AutoHeight": "false"}),
    label("lblPD2", '"Stage: " & galPipe.Selected.Stage & "   |   Outcome: " & galPipe.Selected.Outcome & "\nPersonal data: " & If(galPipe.Selected.PersonalData, "yes", "no") & "   |   Financial data: " & If(galPipe.Selected.FinancialData, "yes", "no") & "   |   Sensitive: " & If(galPipe.Selected.Sensitive, "yes", "no")',
          802, 198, 528, 44, size=9, extra={"AutoHeight": "false"}),
    label("lblEngL", '"AI Foundry Engineer"', 802, 248, 250, 22, size=9, bold=True),
    textinput("txtEngineer", 802, 270, 250, 34, '"Name"', '"Assigned AI Foundry Engineer"', extra={"Default": "galPipe.Selected.AssignedEngineer"}),
    label("lblOwnL", '"Business owner (owns and tests it)"', 1066, 248, 264, 22, size=9, bold=True),
    textinput("txtBizOwner", 1066, 270, 264, 34, '"Name or role"', '"Business owner"', extra={"Default": "galPipe.Selected.BusinessOwner"}),
    ctrl("chkTested", "Classic/CheckBox", {"Text": '"Business owner has tested and accepted it"', "X": 802, "Y": 310, "Width": 360, "Height": 32, "Size": 9,
                                           "Default": "galPipe.Selected.OwnerTested"}),
    label("lblPDpiaL", '"Data protection check"', 1166, 304, 170, 22, size=9, bold=True),
    ctrl("ddPipeDPIA", "Classic/DropDown", {"Items": '["Not needed", "Required", "Complete"]', "X": 1166, "Y": 326, "Width": 164, "Height": 32,
                                             "AccessibleLabel": '"Data protection check status"', "Default": "galPipe.Selected.DPIAStatus"}),
    button("btnSavePipe", '"Save details"', 802, 368, 160, 40, save_pipe, primary=False, extra={"Visible": 'varRole <> "AI Foundry Engineer" || galPipe.Selected.AssignedEngineer = varUserName'}),
    button("btnMove", '"Move to next stage"', 976, 368, 200, 40, move_onselect, extra={"Visible": 'varRole in ["Digital Project Manager", "Admin"]'}),
    label("lblPipeErr", "varPipeErr", 802, 412, 528, 44, size=9, bold=True, color=RED, extra={"Visible": "!IsBlank(varPipeErr)"}),
    label("lblProgL", '"Progress note (engineers record technical progress and feasibility advice)"', 802, 458, 528, 22, size=9, bold=True),
    textinput("txtProgress", 802, 480, 380, 50, '"What has been done or found"', '"Progress note"', extra={"Mode": "TextMode.MultiLine"}),
    button("btnNote", '"Add note"', 1192, 484, 138, 40, note_onselect, primary=False),
    label("lblPHist", '"History"', 802, 536, 300, 22, size=9, bold=True, color=MUTED),
    ctrl("galPipeHist", "Gallery", {"Items": 'SortByColumns(Filter(AIF_DecisionLog, OppRef = galPipe.Selected.OppRef), "ActionAt", SortOrder.Descending)',
                                     "X": 802, "Y": 558, "Width": 528, "Height": 196, "TemplateSize": 52, "TemplatePadding": 0, "AccessibleLabel": '"History"'},
         children=[label("lblPHLine", 'Text(ThisItem.ActionAt, "dd mmm") & "  " & ThisItem.ActionType & ": " & ThisItem.Reason', 0, 0, 510, 32, size=9,
                         extra={"VerticalAlign": "VerticalAlign.Top"}),
                   label("lblPHBy", '"By " & ThisItem.ByName & " (" & ThisItem.ByRole & ")"', 0, 32, 510, 18, size=8, color=MUTED)], variant="Vertical"),
]

# Benefits screen
ben_hours = 'Round(Max(0, Value(txtBHB.Text) - Value(txtBHA.Text)) * Value(txtBTPM.Text) * 12 * Value(txtBPpl.Text), 0)'
ben_save = '''=With({o: galBenOpp.Selected, cat: ddBenCat.Selected.Value, typ: ddBenType.Selected.Value},
 If(IsBlank(o.OppRef), Notify("Choose an opportunity first.", NotificationType.Warning),
  typ = "Actual" && !(o.Stage in ["Live", "Benefits review", "Closed"]), Set(varBenErr, "Actual benefits can only be recorded once the solution is live and in use."),
  cat = "Efficiency" && Value(lblBenHoursNum.Text) <= 0, Set(varBenErr, "For efficiency, enter hours before, hours after, times a month and people."),
  cat = "Financial" && !IsNumeric(txtBPounds.Text), Set(varBenErr, "For financial benefits, enter pounds saved a year."),
  Len(Trim(txtBDesc.Text)) < 5, Set(varBenErr, "Describe the benefit in words."),
  Set(varBenErr, "");
  With({existing: LookUp(AIF_Benefits, OppRef = o.OppRef && Category = cat && BenefitType = typ)},
   Patch(AIF_Benefits, If(IsBlank(existing), Defaults(AIF_Benefits), existing), {Title: o.OppRef, OppRef: o.OppRef, Category: cat, BenefitType: typ,
    BusinessArea: o.BusinessArea, HoursBefore: Value(txtBHB.Text), HoursAfter: Value(txtBHA.Text), TimesPerMonth: Value(txtBTPM.Text), People: Value(txtBPpl.Text),
    HoursPerYear: If(cat = "Efficiency", Value(lblBenHoursNum.Text), 0), PoundsPerYear: If(cat = "Financial", Value(txtBPounds.Text), 0),
    Description: txtBDesc.Text, Baseline: txtBBase.Text, RecordedBy: varUserName, RecordedOn: Now()});
   Patch(AIF_DecisionLog, Defaults(AIF_DecisionLog), {Title: o.OppRef, OppRef: o.OppRef, ActionType: typ & " benefit recorded (" & cat & ")",
    FromStage: o.Stage, ToStage: o.Stage, Reason: txtBDesc.Text & If(IsBlank(existing), "", " (replaces the earlier " & Lower(typ) & " figure, so it is not counted twice)"),
    ByName: varUserName, ByRole: varRole, ActionAt: Now()});
   Notify(typ & " " & Lower(cat) & " benefit saved for " & o.OppRef & If(IsBlank(existing), ".", ". It replaced the earlier figure so it is not counted twice."), NotificationType.Success));
  Reset(txtBDesc); Reset(txtBBase); Reset(txtBPounds)))'''

ben_children = [
    label("lblBenIntro", '"Estimated benefits are recorded at assessment and actual benefits after the solution has been in use. They are kept separate and never added together. One figure per idea, category and type, so nothing is counted twice."',
          24, 140, 1300, 44, size=10, color=MUTED),
    ctrl("galBenOpp", "Gallery", {"Items": 'SortByColumns(Filter(AIF_Opportunities, Outcome = "Taken forward" || Outcome = "Delivered"), "OppRef", SortOrder.Ascending)',
                                   "X": 24, "Y": 190, "Width": 380, "Height": 560, "TemplateSize": 70, "TemplatePadding": 3, "AccessibleLabel": '"Approved opportunities"',
                                   "OnSelect": 'Reset(txtBHB); Reset(txtBHA); Reset(txtBTPM); Reset(txtBPpl); Reset(txtBPounds); Reset(txtBDesc); Reset(txtBBase); Set(varBenErr, "")'},
         children=[rect("recBenCard", 0, 0, "Parent.TemplateWidth", 66, "If(ThisItem.IsSelected, RGBA(235, 243, 252, 1), " + WHITE + ")",
                        extra={"BorderColor": "If(ThisItem.IsSelected, " + BRAND + ", " + BORDER + ")", "BorderThickness": 1}),
                   label("lblBenRef", 'ThisItem.OppRef & "  |  " & ThisItem.Stage', 10, 2, 350, 22, size=9, color=MUTED),
                   label("lblBenTitle", "ThisItem.Title", 10, 22, 350, 40, size=10, bold=True, extra={"AutoHeight": "false"})], variant="Vertical"),
    rect("recBenRec", 420, 190, 440, 560, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    label("lblBenRecH", '"Recorded benefits for " & galBenOpp.Selected.OppRef', 432, 196, 420, 26, size=11, bold=True),
    ctrl("galBenRec", "Gallery", {"Items": 'Filter(AIF_Benefits, OppRef = galBenOpp.Selected.OppRef)', "X": 432, "Y": 226, "Width": 420, "Height": 520,
                                   "TemplateSize": 86, "TemplatePadding": 2, "AccessibleLabel": '"Recorded benefits"'},
         children=[label("lblBRType", 'ThisItem.BenefitType & ": " & ThisItem.Category', 0, 0, 400, 22, size=10, bold=True,
                         color='If(ThisItem.BenefitType = "Actual", ' + GREEN + ', ' + BRAND + ')'),
                   label("lblBRVal", 'If(ThisItem.Category = "Efficiency", Text(ThisItem.HoursPerYear, "#,##0") & " hours a year", ThisItem.Category = "Financial", "£" & Text(ThisItem.PoundsPerYear, "#,##0") & " a year", "Recorded in words (not totalled)") & "  |  " & Text(ThisItem.RecordedOn, "dd mmm yyyy")',
                         0, 22, 400, 22, size=9),
                   label("lblBRDesc", 'ThisItem.Description & ". Basis: " & ThisItem.Baseline', 0, 44, 400, 40, size=8, color=MUTED, extra={"AutoHeight": "false"})], variant="Vertical"),
    rect("recBenForm", 876, 190, 464, 560, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    label("lblBFH", '"Add or update a benefit"', 888, 196, 440, 26, size=11, bold=True),
    label("lblBCatL", '"Category"', 888, 226, 200, 22, size=9, bold=True),
    ctrl("ddBenCat", "Classic/DropDown", {"Items": "colBenefitCats", "X": 888, "Y": 248, "Width": 210, "Height": 34, "AccessibleLabel": '"Benefit category"'}),
    label("lblBTypeL", '"Estimated or actual"', 1110, 226, 200, 22, size=9, bold=True),
    ctrl("ddBenType", "Classic/DropDown", {"Items": '["Estimated", "Actual"]', "X": 1110, "Y": 248, "Width": 218, "Height": 34, "AccessibleLabel": '"Estimated or actual benefit"'}),
    label("lblBEffH", '"Efficiency: hours before and after each time, times a month and people"', 888, 290, 440, 22, size=9, bold=True,
          extra={"Visible": 'ddBenCat.Selected.Value = "Efficiency"'}),
    textinput("txtBHB", 888, 314, 100, 34, '"Before"', '"Hours before each time"', extra={"Default": "galBenOpp.Selected.HoursPerTask", "Visible": 'ddBenCat.Selected.Value = "Efficiency"'}),
    textinput("txtBHA", 996, 314, 100, 34, '"After"', '"Hours after each time"', extra={"Visible": 'ddBenCat.Selected.Value = "Efficiency"'}),
    textinput("txtBTPM", 1104, 314, 100, 34, '"Times/month"', '"Times a month"', extra={"Default": "galBenOpp.Selected.TimesPerMonth", "Visible": 'ddBenCat.Selected.Value = "Efficiency"'}),
    textinput("txtBPpl", 1212, 314, 116, 34, '"People"', '"Number of people"', extra={"Default": "galBenOpp.Selected.PeopleInvolved", "Visible": 'ddBenCat.Selected.Value = "Efficiency"'}),
    label("lblBenHoursNum", ben_hours, 1400, 0, 10, 10, size=9, extra={"Visible": "false"}),
    label("lblBenHours", 'If(IsBlank(txtBHA.Text), "Enter the hours after the change to see the yearly saving.", "= " & Text(Value(lblBenHoursNum.Text), "#,##0") & " hours a year (about £" & Text(Value(lblBenHoursNum.Text) * varRate, "#,##0") & " at £" & varRate & " an hour, an assumption set in Settings)")',
          888, 352, 440, 40, size=9, color=MUTED, extra={"Visible": 'ddBenCat.Selected.Value = "Efficiency"'}),
    label("lblBPoundsL", '"Financial: pounds saved a year"', 888, 290, 440, 22, size=9, bold=True, extra={"Visible": 'ddBenCat.Selected.Value = "Financial"'}),
    textinput("txtBPounds", 888, 314, 200, 34, '"e.g. 1200"', '"Pounds saved a year"', extra={"Visible": 'ddBenCat.Selected.Value = "Financial"'}),
    label("lblBWordsNote", '"This category is recorded in words. It appears in reports but is not added to the totals."', 888, 290, 440, 44, size=9, color=MUTED,
          extra={"Visible": '!(ddBenCat.Selected.Value in ["Efficiency", "Financial"])'}),
    label("lblBDescL", '"Describe the benefit"', 888, 398, 440, 22, size=9, bold=True),
    textinput("txtBDesc", 888, 420, 440, 60, '"For example: managers no longer re-type leaver details"', '"Describe the benefit"', extra={"Mode": "TextMode.MultiLine"}),
    label("lblBBaseL", '"How was it worked out? (baseline or evidence)"', 888, 486, 440, 22, size=9, bold=True),
    textinput("txtBBase", 888, 508, 440, 60, '"For example: timed with HR over two weeks"', '"Baseline or evidence"', extra={"Mode": "TextMode.MultiLine"}),
    label("lblBenErr", "varBenErr", 888, 574, 440, 44, size=9, bold=True, color=RED, extra={"Visible": "!IsBlank(varBenErr)"}),
    button("btnBenSave", '"Save benefit"', 888, 626, 200, 44, ben_save),
]

# Dashboard screen
dash_onvis = '''=ClearCollect(colOpp, AIF_Opportunities); ClearCollect(colBen, AIF_Benefits)'''
kpi = [
    ("Open ideas", 'CountRows(Filter(colOpp, !(Stage in ["Closed", "Live", "Benefits review"])))'),
    ("In delivery", 'CountRows(Filter(colOpp, Stage in ["Backlog", "In build", "Business testing"]))'),
    ("Delivered", 'CountRows(Filter(colOpp, Stage in ["Live", "Benefits review"]) ) + CountRows(Filter(colOpp, Outcome = "Delivered" && Stage = "Closed"))'),
    ("Stuck", 'CountRows(Filter(colOpp, DateDiff(StageChanged, Now(), TimeUnit.Days) > varStuckDays && !(Stage in ["Live", "Benefits review", "Closed", "Deferred"])))'),
    ("Waiting for requester", 'CountRows(Filter(colOpp, Stage = "Waiting for requester"))'),
]
dash_children = []
x = 24
for i, (name, f) in enumerate(kpi):
    dash_children += [rect(f"recK{i}", x, 140, 252, 96, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
                      label(f"lblKV{i}", f, x + 12, 146, 230, 50, size=24, bold=True, color=RED if name == "Stuck" else BRAND),
                      label(f"lblKN{i}", f'"{name}"', x + 12, 196, 230, 30, size=10, color=MUTED)]
    x += 264
summary = '''"In one minute: " & CountRows(colOpp) & " opportunities recorded. " & lblKV1.Text & " are in delivery and " & lblKV2.Text & " have been delivered. " & lblKV3.Text & " are stuck. Actual benefit achieved so far is " & Text(Sum(Filter(colBen, BenefitType = "Actual"), HoursPerYear), "#,##0") & " staff hours a year and £" & Text(Sum(Filter(colBen, BenefitType = "Actual"), PoundsPerYear), "#,##0") & " a year, against " & Text(Sum(Filter(colBen, BenefitType = "Estimated"), HoursPerYear), "#,##0") & " hours and £" & Text(Sum(Filter(colBen, BenefitType = "Estimated"), PoundsPerYear), "#,##0") & " estimated at assessment. Estimates and actuals are shown separately and never added together."'''
stage_html = '''"<div style='font-family:Segoe UI,Arial;font-size:13px;color:#242424'><div style='font-weight:600;margin-bottom:6px'>Opportunities by stage</div>" &
Concat(colStages, With({n: CountRows(Filter(colOpp, Stage = SettingValue))},
 "<div style='display:flex;align-items:center;margin:3px 0'><div style='width:150px'>" & SettingValue & "</div><div style='background:#0F6CBD;height:16px;width:" & n * 22 & "px'></div><div style='margin-left:6px;font-weight:600'>" & n & "</div></div>")) & "</div>"'''
ben_html = '''"<div style='font-family:Segoe UI,Arial;font-size:13px;color:#242424'><div style='font-weight:600;margin-bottom:6px'>Benefits by category (a year)</div><table style='border-collapse:collapse;width:100%'><tr style='background:#F0F0F0'><th style='text-align:left;padding:4px'>Category</th><th style='text-align:right;padding:4px'>Estimated</th><th style='text-align:right;padding:4px'>Actual</th></tr>" &
Concat(colBenefitCats, With({e: Filter(colBen, Category = Value && BenefitType = "Estimated"), a: Filter(colBen, Category = Value && BenefitType = "Actual")},
 "<tr><td style='padding:4px;border-top:1px solid #D1D1D1'>" & Value & "</td><td style='text-align:right;padding:4px;border-top:1px solid #D1D1D1'>" &
 Switch(Value, "Efficiency", Text(Sum(e, HoursPerYear), "#,##0") & " h", "Financial", "£" & Text(Sum(e, PoundsPerYear), "#,##0"), CountRows(e) & " in words") &
 "</td><td style='text-align:right;padding:4px;border-top:1px solid #D1D1D1'>" &
 Switch(Value, "Efficiency", Text(Sum(a, HoursPerYear), "#,##0") & " h", "Financial", "£" & Text(Sum(a, PoundsPerYear), "#,##0"), CountRows(a) & " in words") & "</td></tr>")) &
"</table><div style='font-size:11px;color:#616161;margin-top:6px'>Hours convert to about £" & Text(Sum(Filter(colBen, BenefitType = "Actual"), HoursPerYear) * varRate, "#,##0") & " actual at £" & varRate & " an hour (assumption, changeable in Settings).</div></div>"'''
area_html = '''"<div style='font-family:Segoe UI,Arial;font-size:13px;color:#242424'><div style='font-weight:600;margin-bottom:6px'>By business area</div><table style='border-collapse:collapse;width:100%'><tr style='background:#F0F0F0'><th style='text-align:left;padding:4px'>Area</th><th style='text-align:right;padding:4px'>Ideas</th><th style='text-align:right;padding:4px'>Est. hours</th><th style='text-align:right;padding:4px'>Actual hours</th></tr>" &
Concat(colAreas, "<tr><td style='padding:4px;border-top:1px solid #D1D1D1'>" & Value & "</td><td style='text-align:right;padding:4px;border-top:1px solid #D1D1D1'>" & CountRows(Filter(colOpp, BusinessArea = Value)) &
 "</td><td style='text-align:right;padding:4px;border-top:1px solid #D1D1D1'>" & Text(Sum(Filter(colBen, BusinessArea = Value && BenefitType = "Estimated"), HoursPerYear), "#,##0") &
 "</td><td style='text-align:right;padding:4px;border-top:1px solid #D1D1D1'>" & Text(Sum(Filter(colBen, BusinessArea = Value && BenefitType = "Actual"), HoursPerYear), "#,##0") & "</td></tr>") & "</table></div>"'''
stuck_items = 'SortByColumns(Filter(colOpp, DateDiff(StageChanged, Now(), TimeUnit.Days) > varStuckDays && !(Stage in ["Live", "Benefits review", "Closed", "Deferred"])), "StageChanged", SortOrder.Ascending)'
dash_children += [
    rect("recSum", 24, 246, 1316, 70, "RGBA(235, 243, 252, 1)", extra={"BorderColor": BRAND, "BorderThickness": 1}),
    label("lblSummary", summary, 36, 250, 1294, 62, size=10, extra={"AutoHeight": "false"}),
    rect("recStageBox", 24, 326, 420, 420, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    ctrl("htmStages", "HtmlViewer", {"HtmlText": stage_html, "X": 32, "Y": 332, "Width": 404, "Height": 410}),
    rect("recBenBox", 456, 326, 440, 420, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    ctrl("htmBen", "HtmlViewer", {"HtmlText": ben_html, "X": 464, "Y": 332, "Width": 424, "Height": 410}),
    rect("recAreaBox", 908, 326, 432, 250, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    ctrl("htmArea", "HtmlViewer", {"HtmlText": area_html, "X": 916, "Y": 332, "Width": 416, "Height": 240}),
    rect("recStuckBox", 908, 586, 432, 160, WHITE, extra={"BorderColor": RED, "BorderThickness": 1}),
    label("lblStuckH", '"Stuck or waiting too long"', 920, 590, 400, 24, size=10, bold=True, color=RED),
    ctrl("galStuck", "Gallery", {"Items": stuck_items, "X": 920, "Y": 614, "Width": 410, "Height": 128, "TemplateSize": 26, "TemplatePadding": 0,
                                  "AccessibleLabel": '"Stuck opportunities"'},
         children=[label("lblStuckLine", 'ThisItem.OppRef & ": " & ThisItem.Stage & " for " & DateDiff(ThisItem.StageChanged, Now(), TimeUnit.Days) & " days, " & ThisItem.Title', 0, 0, 400, 24, size=9)], variant="Vertical"),
    button("btnDashRefresh", '"Refresh"', 1220, 104, 120, 34, 'Refresh(AIF_Opportunities); Refresh(AIF_Benefits); ClearCollect(colOpp, AIF_Opportunities); ClearCollect(colBen, AIF_Benefits)', primary=False),
]

# Hackathon screen
hack_onvis = '''=Set(varHackErr, ""); If(CountRows(colHack) = 0, ClearCollect(colHack, ForAll(Sequence(5), {Row: Value, IdeaTitle: "", IdeaProblem: ""})))'''
hack_save = '''=If(IsBlank(txtHackName.Text) || IsBlank(ddHackArea.Selected.Value), Set(varHackErr, "Enter the hackathon name and the business area first."),
 CountRows(Filter(colHack, Len(Trim(IdeaTitle)) >= 5)) = 0, Set(varHackErr, "Add at least one idea with a name of 5 characters or more."),
 Set(varHackErr, "");
 Set(varBase, Max(AIF_Opportunities, Value(Right(OppRef, 4))));
 ClearCollect(colHackValid, Filter(colHack, Len(Trim(IdeaTitle)) >= 5));
 ForAll(Sequence(CountRows(colHackValid)), With({r: Index(colHackValid, Value), ref: "AIF-" & Text(varBase + Value, "0000")},
  Patch(AIF_Opportunities, Defaults(AIF_Opportunities), {Title: Trim(r.IdeaTitle), OppRef: ref, Problem: r.IdeaProblem, WhoHasIt: ddHackArea.Selected.Value & " staff",
   BusinessArea: ddHackArea.Selected.Value, Source: "Hackathon", HackathonName: txtHackName.Text, Category: "Not yet assigned", Stage: "Submitted", Outcome: "Open",
   RequesterName: varUserName, RequesterEmail: varUserEmail, StageChanged: Now(), SubmittedOn: Now(), DPIAStatus: "Not needed", OwnerTested: false,
   PersonalData: false, FinancialData: false, Sensitive: false});
  Patch(AIF_DecisionLog, Defaults(AIF_DecisionLog), {Title: ref, OppRef: ref, ActionType: "Submitted", FromStage: "", ToStage: "Submitted",
   Reason: "Recorded during " & txtHackName.Text, ByName: varUserName, ByRole: varRole, ActionAt: Now()})));
 Notify(CountRows(colHackValid) & " hackathon ideas added to the triage queue.", NotificationType.Success);
 ClearCollect(colHack, ForAll(Sequence(5), {Row: Value, IdeaTitle: "", IdeaProblem: ""})); Reset(txtHackName); Reset(ddHackArea))'''
hack_children = [
    label("lblHackIntro", '"Record several ideas from a hackathon at once. Each one gets its own reference and joins the same triage queue as any other idea."', 24, 140, 1000, 26, size=10, color=MUTED),
    label("lblHNameL", '"Hackathon name *"', 24, 172, 300, 22, size=10, bold=True),
    textinput("txtHackName", 24, 194, 400, 36, '"For example: Student Services hackathon, Dec 2026"', '"Hackathon name"'),
    label("lblHAreaL", '"Business area *"', 440, 172, 300, 22, size=10, bold=True),
    ctrl("ddHackArea", "Classic/DropDown", {"Items": "colAreas", "X": 440, "Y": 194, "Width": 300, "Height": 36, "AccessibleLabel": '"Business area, required"',
                                            "Default": '""', "AllowEmptySelection": "true"}),
    ctrl("galHack", "Gallery", {"Items": "colHack", "X": 24, "Y": 242, "Width": 1316, "Height": 400, "TemplateSize": 76, "TemplatePadding": 2, "AccessibleLabel": '"Hackathon ideas"'},
         children=[label("lblHRow", '"Idea " & ThisItem.Row', 0, 20, 70, 30, size=10, bold=True),
                   textinput("txtHTitle", 76, 4, 420, 34, '"Short name"', '"Idea " & ThisItem.Row & " name"', extra={"Default": "ThisItem.IdeaTitle", "OnChange": "Patch(colHack, ThisItem, {IdeaTitle: Self.Text})"}),
                   textinput("txtHProb", 508, 4, 780, 66, '"What is the problem? (plain words)"', '"Idea " & ThisItem.Row & " problem"',
                             extra={"Default": "ThisItem.IdeaProblem", "Mode": "TextMode.MultiLine", "OnChange": "Patch(colHack, ThisItem, {IdeaProblem: Self.Text})"})], variant="Vertical"),
    button("btnHackAdd", '"Add another row"', 24, 650, 200, 40, 'Collect(colHack, {Row: CountRows(colHack) + 1, IdeaTitle: "", IdeaProblem: ""})', primary=False),
    label("lblHackErr", "varHackErr", 240, 650, 700, 40, size=10, bold=True, color=RED, extra={"Visible": "!IsBlank(varHackErr)"}),
    button("btnHackSave", '"Add all ideas to the queue"', 1060, 650, 280, 44, hack_save),
]

# Settings screen
set_children = [
    label("lblSetIntro", '"Only the Foundry admin can change these. Changes apply straight away, so stages, criteria weights and assumptions can change without rebuilding the app."', 24, 140, 1300, 26, size=10, color=MUTED),
    rect("recSetCrit", 24, 172, 640, 360, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    label("lblSetCritH", '"Criteria weights. Total: " & Sum(Filter(AIF_Settings, SettingType = "Criterion"), Weight) & If(Sum(Filter(AIF_Settings, SettingType = "Criterion"), Weight) <> 100, " (must be 100)", "")', 36, 178, 620, 26, size=11, bold=True,
          color='If(Sum(Filter(AIF_Settings, SettingType = "Criterion"), Weight) <> 100, ' + RED + ', ' + TEXT + ')'),
    ctrl("galSetCrit", "Gallery", {"Items": 'Sort(Filter(AIF_Settings, SettingType = "Criterion"), SortOrder)', "X": 36, "Y": 210, "Width": 620, "Height": 310, "TemplateSize": 56,
                                    "TemplatePadding": 2, "AccessibleLabel": '"Criteria weights"'},
         children=[label("lblSCName", 'ThisItem.Title & " (" & ThisItem.Direction & ")"', 0, 10, 380, 30, size=10),
                   textinput("txtSCW", 400, 8, 100, 34, '"Weight"', '"Weight for " & ThisItem.Title', extra={"Default": "ThisItem.Weight"}),
                   button("btnSCSave", '"Save"', 512, 8, 90, 34, 'Patch(AIF_Settings, ThisItem, {Weight: Value(txtSCW.Text)}); ClearCollect(colCriteria, Sort(Filter(AIF_Settings, SettingType = "Criterion"), SortOrder)); Notify("Weight saved.", NotificationType.Success)', primary=False)],
         variant="Vertical"),
    rect("recSetPar", 680, 172, 660, 200, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    label("lblSetParH", '"Assumptions and thresholds"', 692, 178, 620, 26, size=11, bold=True),
    ctrl("galSetPar", "Gallery", {"Items": 'Filter(AIF_Settings, SettingType = "Parameter")', "X": 692, "Y": 210, "Width": 640, "Height": 150, "TemplateSize": 56,
                                   "TemplatePadding": 2, "AccessibleLabel": '"Assumptions"'},
         children=[label("lblSPName", "ThisItem.Title", 0, 10, 400, 30, size=10),
                   textinput("txtSPV", 420, 8, 100, 34, '"Value"', '"Value for " & ThisItem.Title', extra={"Default": "ThisItem.Weight"}),
                   button("btnSPSave", '"Save"', 532, 8, 90, 34, 'Patch(AIF_Settings, ThisItem, {Weight: Value(txtSPV.Text)}); Set(varStuckDays, LookUp(AIF_Settings, SettingValue = "StuckDays").Weight); Set(varRate, LookUp(AIF_Settings, SettingValue = "HourlyRate").Weight); Notify("Saved.", NotificationType.Success)', primary=False)],
         variant="Vertical"),
    rect("recSetList", 680, 382, 660, 370, WHITE, extra={"BorderColor": BORDER, "BorderThickness": 1}),
    label("lblSetListH", '"Stages, business areas, categories and outcomes (edit the AIF_Settings list to add new ones)"', 692, 388, 640, 26, size=10, bold=True),
    ctrl("galSetList", "Gallery", {"Items": 'Sort(Filter(AIF_Settings, SettingType in ["Stage", "BusinessArea", "Category", "BenefitCategory", "Outcome"]), SettingType)', "X": 692, "Y": 416, "Width": 640, "Height": 330,
                                    "TemplateSize": 26, "TemplatePadding": 0, "AccessibleLabel": '"Configurable lists"'},
         children=[label("lblSLLine", 'ThisItem.SettingType & ": " & ThisItem.Title', 0, 0, 620, 24, size=9)], variant="Vertical"),
]

SCREENS = [
    ("scrHome", "Home", home_children, home_onvis),
    ("scrSubmit", "Submit an idea", submit_children, '=Set(varSubmitErr, ""); Reset(ddArea)'),
    ("scrConfirm", "Idea received", confirm_children, None),
    ("scrMyRequests", "My requests", my_children, "=Reset(galMy)"),
    ("scrTriage", "Triage and assessment", triage_children, '=Set(varTriageErr, ""); Reset(ddOutcome)'),
    ("scrPipeline", "Pipeline", pipe_children, '=Set(varPipeErr, "")'),
    ("scrBenefits", "Benefits", ben_children, '=Set(varBenErr, "")'),
    ("scrDashboard", "Governance dashboard", dash_children, dash_onvis),
    ("scrHackathon", "Hackathon ideas", hack_children, hack_onvis),
    ("scrSettings", "Settings (admin)", set_children, None),
]

os.makedirs("src", exist_ok=True)
for sid, title, kids, onvis in SCREENS:
    y = screen(sid, title, kids, onvis)
    open(f"src/{sid}.pa.yaml", "w").write(y)
    print(sid, len(y))
