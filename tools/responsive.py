"""Responsive layout for the AI Foundry Opportunity Hub screens.

The screens are designed once on a 1366 x 768 grid. This module turns that design into a
responsive layout:
  * wide windows (1000 px or more): panels keep their positions but stretch with the window
    width, and the page scrolls down if the window is shorter than the content;
  * narrow windows (phones, tablets held upright): every control is placed in one column,
    in reading order, full width, and the page scrolls down.
The phone positions are worked out here from the design, so the app needs no extra logic.
"""
import math
import re

PH = "App.Width < 1000"          # narrow layout switch
Y0 = 136                         # design y where the page body starts
P = 343                          # phone content width used to estimate text wrapping
BTYPES_FULL = ("Classic/DropDown", "Classic/CheckBox", "Classic/Slider", "Gallery", "HtmlViewer", "Label")


def num(v):
    m = re.match(r"^=(-?\d+(?:\.\d+)?)$", v.strip()) if v else None
    return float(m.group(1)) if m else None


def first_num(v):
    m = re.findall(r"-?\d+(?:\.\d+)?", v or "")
    return float(m[0]) if m else 0.0


class Item:
    def __init__(self, s):
        self.lines = s.split("\n")
        self.name = self.lines[0].strip()[2:-1]
        self.ctype = self.lines[1].split("Control:")[1].strip()
        self.props = {}
        for i, l in enumerate(self.lines):
            if l.startswith("    Children:"):
                break
            m = re.match(r"^      (\w+): (.*)$", l)
            if m:
                self.props[m.group(1)] = m.group(2)
        g = lambda k, d=0.0: num(self.props.get(k, "")) if num(self.props.get(k, "")) is not None else d
        self.x, self.w, self.h = g("X"), g("Width", 0.0), g("Height", 0.0)
        self.yf = self.props.get("Y", "=0")
        self.y = num(self.yf) if num(self.yf) is not None else first_num(self.yf)
        self.conditional = "Visible" in self.props
        self.helper = self.x >= 1400
        self.py = None
        self.ph = None

    # editing helpers
    def set(self, key, formula):
        val = "=" + formula if not formula.startswith("=") else formula
        for i, l in enumerate(self.lines):
            if l.startswith("    Children:"):
                break
            if re.match(rf"^      {key}: ", l):
                # remove any continuation lines of a block value
                j = i + 1
                while j < len(self.lines) and self.lines[j].startswith("        ") and not self.lines[j].startswith("    Children:"):
                    j += 1
                self.lines[i:j] = [f"      {key}: {val}"]
                return
        k = self.lines.index("    Properties:")
        self.lines.insert(k + 1, f"      {key}: {val}")

    def text(self):
        return "\n".join(self.lines)

    def inside(self, r, tol=2):
        return (self.x >= r.x - tol and self.y >= r.y - tol and self.x + self.w <= r.x + r.w + tol
                and self.y + self.h <= r.y + r.h + tol)


def phone_height(it):
    if it.ctype == "Label":
        size = num(it.props.get("Size", "=11")) or 11
        if it.w <= P:
            return it.h
        t = it.props.get("Text", "")
        literal = t.startswith('="') and t.endswith('"') and '" &' not in t and '& "' not in t
        if literal:
            chars = len(t) - 3
            lines = math.ceil(chars * size * 0.62 / P)
            need = math.ceil(lines * size * 1.33 * 1.3 + 6)
            return max(it.h, min(need, it.h * math.ceil(it.w / P)))
        factor = math.ceil(it.w / P)
        factor = min(2, factor) if it.h <= 30 else min(3, factor)
        return it.h * factor
    if it.ctype == "Gallery":
        return {"galSetCrit": 460, "galSetPar": 190}.get(it.name, min(it.h, 420))
    if it.ctype == "HtmlViewer":
        return {"htmBen": 460, "htmArea": 340}.get(it.name, it.h)
    return it.h


def phone_width(it):
    if it.ctype == "Classic/Button":
        return f"Min({int(it.w)}, Parent.Width - 32)"
    if it.ctype == "Classic/TextInput" and it.w < 150:
        return str(int(it.w))
    return "Parent.Width - 32"


def groups_of(items):
    """Pair a label with the input directly under it, so they stay together on a phone."""
    used, out = set(), []
    for a in items:
        if a.name in used:
            continue
        g = [a]
        if a.ctype == "Label":
            for b in items:
                if b is a or b.name in used or b.ctype in ("Label", "Rectangle"):
                    continue
                if abs(b.x - a.x) <= 4 and -4 <= b.y - (a.y + a.h) <= 8:
                    g.append(b)
                    used.add(b.name)
                    break
        used.add(a.name)
        out.append(g)
    return out


def bbox(group):
    x = min(i.x for i in group); y = min(i.y for i in group)
    return x, y, max(i.x + i.w for i in group) - x, max(i.y + i.h for i in group) - y


def overlaps(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw - 1 and bx < ax + aw - 1 and ay < by + bh - 1 and by < ay + ah - 1


def layout(children, splits=(), first=(), last=()):
    """Return (top_items, body_items, phone_total_height, wide_total_height)."""
    items = [Item(c) for c in children]
    top = [i for i in items if not i.helper and i.y < Y0 - 6]
    body = [i for i in items if i not in top]
    col = lambda x: sum(1 for s in splits if x >= s)

    rects = [i for i in body if i.ctype == "Rectangle"]
    outer = [r for r in rects if not any(r is not o and r.inside(o) for o in rects)]
    member_of = {}
    for r in outer:
        for i in body:
            if i is not r and not i.helper and i.inside(r):
                member_of[i.name] = r.name

    flow = [i for i in body if not i.helper]
    standalone = [i for i in flow if i.ctype != "Rectangle" and i.name not in member_of]
    units = []
    for g in groups_of(sorted(standalone, key=lambda i: (i.y, i.x))):
        units.append(("g", g))
    for r in outer:
        mem = [i for i in flow if member_of.get(i.name) == r.name and i.ctype != "Rectangle"]
        if mem:
            units.append(("r", r, mem))

    def ukey(u):
        if u[0] == "g":
            x, y, _, _ = bbox(u[1])
            names = [i.name for i in u[1]]
        else:
            x, y, names = u[1].x, u[1].y, [u[1].name]
        pri = 0 if any(n in first for n in names) else (2 if any(n in last for n in names) else 1)
        return (pri, col(x), y, x)

    units.sort(key=ukey)
    order = []    # (item, gap above it on a phone)
    for u in units:
        if u[0] == "g":
            for k, it in enumerate(sorted(u[1], key=lambda i: (i.y, i.x))):
                order.append((it, 2 if k else 14))
        else:
            mem = u[2]
            gs = sorted(groups_of(sorted(mem, key=lambda i: (i.y, i.x))),
                        key=lambda g: (col(bbox(g)[0]), bbox(g)[1], bbox(g)[0]))
            for gi, g in enumerate(gs):
                for k, it in enumerate(sorted(g, key=lambda i: (i.y, i.x))):
                    order.append((it, 2 if k else (30 if gi == 0 else 10)))
            order.append((None, 22))   # room for the card padding before the next block
    # phone position of each control is "just under the previous visible one"
    prev, extra = None, 0
    chain = []
    for it, gap in order:
        if it is None:
            extra = gap
            continue
        it.ph = phone_height(it)
        it.prev = prev
        it.gap = gap + extra
        extra = 0
        chain.append(it)
        prev = it
    for r in rects:
        inner = [i for i in chain if i is not r and i.inside(r)]
        r.first, r.last = (inner[0], inner[-1]) if inner else (None, None)
    wide_total = max(i.y + i.h for i in body if not i.helper) - Y0 + 24
    last = chain[-1]
    phone_total = f"{last.name}.Y + {last.name}.Height + 32"
    return top, body, phone_total, wide_total


def apply_body(body):
    for it in body:
        if it.helper:
            it.set("Y", f"{int(it.y) - Y0}")
            continue
        yf = it.yf[1:] if it.yf.startswith("=") else it.yf
        wide_y = f"{int(it.y) - Y0}" if num(it.yf) is not None else f"({yf}) - {Y0}"
        wide_x = f"Parent.Width * {int(it.x)} / 1366"
        wide_w = f"Parent.Width * {int(it.w)} / 1366"
        if it.ctype == "Rectangle":
            if getattr(it, "first", None) is None:
                vis = it.props.get("Visible")
                it.set("Visible", f"!({PH})" + (f" && ({vis[1:]})" if vis else ""))
                it.set("X", wide_x); it.set("Y", wide_y); it.set("Width", wide_w)
                continue
            f, l = it.first.name, it.last.name
            it.set("X", f"If({PH}, 8, {wide_x})")
            it.set("Y", f"If({PH}, {f}.Y - 10, {wide_y})")
            it.set("Width", f"If({PH}, Parent.Width - 16, {wide_w})")
            it.set("Height", f"If({PH}, {l}.Y + {l}.Height - {f}.Y + 20, {int(it.h)})")
            continue
        if not hasattr(it, "prev"):
            continue
        if it.prev is None:
            py = f"{it.gap}"
        else:
            p = it.prev.name
            py = f"{p}.Y + If({p}.Visible, {p}.Height + {it.gap}, 0)"
        it.set("X", f"If({PH}, 16, {wide_x})")
        it.set("Y", f"If({PH}, {py}, {wide_y})")
        it.set("Width", f"If({PH}, {phone_width(it)}, {wide_w})")
        if it.ctype == "Label":
            it.set("AutoHeight", PH)
        elif int(it.ph) != int(it.h):
            it.set("Height", f"If({PH}, {int(it.ph)}, {int(it.h)})")


GALLERY_PHONE = {
    # gallery: {"TemplateSize": phone value, child: {prop: (phone formula, wide formula)}}
    "galRoles": {"TemplateSize": 132, "recRoleCard": {"Height": ("126", "70")},
                 "lblRoleName": {"Width": ("Parent.TemplateWidth - 32", "520")},
                 "lblRoleDoes": {"Width": ("Parent.TemplateWidth - 32", "600"), "Height": ("40", "28")},
                 "btnPickRole": {"X": ("16", "Parent.TemplateWidth - 180"), "Y": ("84", "16")}},
    "galMy": {"TemplateSize": 116, "recMyCard": {"Height": ("110", "86")},
              "lblMyTitle": {"Height": ("50", "28"), "Width": ("Parent.TemplateWidth - 24", "Min(520, Parent.TemplateWidth - 20)")},
              "lblMyStatus": {"Y": ("80", "54"), "Width": ("Parent.TemplateWidth - 24", "Min(520, Parent.TemplateWidth - 20)")}},
    "galTriage": {"TemplateSize": 116, "recTriCard": {"Height": ("110", "90")},
                  "lblTriRef": {"Height": ("36", "22"), "Width": ("Parent.TemplateWidth - 20", "Min(370, Parent.TemplateWidth - 18)")},
                  "lblTriTitle": {"Y": ("40", "24"), "Width": ("Parent.TemplateWidth - 20", "Min(370, Parent.TemplateWidth - 18)")},
                  "lblTriFlags": {"Y": ("84", "64"), "Width": ("Parent.TemplateWidth - 20", "Min(370, Parent.TemplateWidth - 18)")}},
    "galSetCrit": {"TemplateSize": 90,
                   "lblSCName": {"Y": ("2", "10"), "Width": ("Parent.TemplateWidth - 8", "Min(380, Parent.TemplateWidth - 228)")},
                   "txtSCW": {"X": ("0", "Parent.TemplateWidth - 220"), "Y": ("36", "8")},
                   "btnSCSave": {"X": ("112", "Parent.TemplateWidth - 108"), "Y": ("36", "8")}},
    "galSetPar": {"TemplateSize": 90,
                  "lblSPName": {"Y": ("2", "10"), "Width": ("Parent.TemplateWidth - 8", "Min(400, Parent.TemplateWidth - 228)")},
                  "txtSPV": {"X": ("0", "Parent.TemplateWidth - 220"), "Y": ("36", "8")},
                  "btnSPSave": {"X": ("112", "Parent.TemplateWidth - 108"), "Y": ("36", "8")}},
    "galHack": {"TemplateSize": 150,
                "lblHRow": {"Y": ("0", "20")},
                "txtHTitle": {"X": ("0", "76"), "Y": ("28", "4"), "Width": ("Parent.TemplateWidth - 8", "420")},
                "txtHProb": {"X": ("0", "508"), "Y": ("68", "4"), "Width": ("Parent.TemplateWidth - 8", "Parent.TemplateWidth - 516")}},
}


def apply_gallery(it):
    """Make the controls inside a gallery row follow the row width."""
    if it.ctype != "Gallery":
        return
    gw = it.w
    over = GALLERY_PHONE.get(it.name, {})
    if "TemplateSize" in over:
        it.set("TemplateSize", f"If({PH}, {over['TemplateSize']}, {it.props['TemplateSize'][1:]})")
    try:
        k = it.lines.index("    Children:")
    except ValueError:
        return
    # split children
    blocks, cur = [], None
    for i in range(k + 1, len(it.lines)):
        if re.match(r"^      - \w+:$", it.lines[i]):
            cur = [i]
            blocks.append(cur)
        elif cur is not None:
            cur.append(i)
    kids = []
    for b in blocks:
        name = it.lines[b[0]].strip()[2:-1]
        props = {}
        for i in b:
            m = re.match(r"^            (X|Y|Width|Height): (.*)$", it.lines[i])
            if m:
                props[m.group(1)] = (i, m.group(2))
        kids.append((name, props))
    rights = [num(p["X"][1]) for n, p in kids if "X" in p and num(p["X"][1]) is not None and num(p["X"][1]) > gw * 0.5]
    reserve = (gw - min(rights) + 8) if rights else 8
    for name, props in kids:
        ov = over.get(name, {})
        for key in ("X", "Y", "Width", "Height"):
            if key in ov:
                ph, wd = ov[key]
                i = props[key][0] if key in props else None
                line = f"            {key}: =If({PH}, {ph}, {wd})"
                if i is not None:
                    it.lines[i] = line
                continue
        if ov:
            continue
        x = num(props["X"][1]) if "X" in props else None
        w = num(props["Width"][1]) if "Width" in props else None
        if x is None:
            continue
        if x > gw * 0.5:
            it.lines[props["X"][0]] = f"            X: =Parent.TemplateWidth - {int(gw - x)}"
        elif w is not None:
            it.lines[props["Width"][0]] = f"            Width: =Min({int(w)}, Parent.TemplateWidth - {int(x + reserve)})"


def header_items(items):
    """Header controls: stack on a phone."""
    out = []
    for it in items:
        n = it.name
        if n.startswith("recHdr_"):
            it.set("Height", f"If({PH}, 112, 96)")
        elif n.startswith("lblApp_"):
            it.set("Size", f"If({PH}, 14, 18)"); it.set("Height", f"If({PH}, 30, 40)")
            it.set("Width", f"If({PH}, Parent.Width - 48, 480)")
        elif n.startswith("lblWho_"):
            it.set("X", f"If({PH}, 24, Parent.Width - 766)"); it.set("Y", f"If({PH}, 34, 6)")
            it.set("Width", f"If({PH}, Parent.Width - 48, 742)"); it.set("Height", f"If({PH}, 26, 40)")
            it.set("Size", f"If({PH}, 9, 10)"); it.set("Align", f"If({PH}, Align.Left, Align.Right)")
        elif n.startswith("lblTitle_"):
            it.set("Y", f"If({PH}, 114, 100)"); it.set("Width", f"If({PH}, Parent.Width - 160, Parent.Width - 200)")
            it.set("Size", f"If({PH}, 13, 16)")
        out.append(it)
    return out


def nav_container(sid, navs):
    """The navigation buttons go in a row that scrolls sideways when it does not fit."""
    kids = []
    for it in navs:
        keep, skip = [], False
        for l in it.lines:
            if re.match(r"^      (X|Y): ", l):
                skip = True
                continue
            if skip and l.startswith("        "):
                continue
            skip = False
            keep.append(l)
        it.lines = keep
        it.set("FillPortions", "0")
        it.set("LayoutMinWidth", it.props["Width"][1:])
        kids.append(it.text())
    lines = [f"- conNav_{sid}:", "    Control: GroupContainer@1.5.0", "    Variant: AutoLayout", "    Properties:",
             "      LayoutDirection: =LayoutDirection.Horizontal", "      LayoutGap: =8",
             "      LayoutOverflowX: =LayoutOverflow.Scroll", "      LayoutAlignItems: =LayoutAlignItems.Start",
             "      X: =24", f"      Y: =If({PH}, 64, 52)", "      Width: =Parent.Width - 48", "      Height: =44",
             "    Children:"]
    for k in kids:
        lines += ["      " + l if l else l for l in k.split("\n")]
    return "\n".join(lines)


def body_container(sid, body, phone_total, wide_total):
    inner = [f"- conMain_{sid}:", "    Control: GroupContainer@1.5.0", "    Variant: ManualLayout", "    Properties:",
             "      AlignInContainer: =AlignInContainer.Stretch", "      FillPortions: =0",
             f"      Height: =If({PH}, {phone_total}, {int(wide_total)})",
             f"      LayoutMinHeight: =If({PH}, {phone_total}, {int(wide_total)})",
             "    Children:"]
    for it in body:
        inner += ["      " + l if l else l for l in it.text().split("\n")]
    outer = [f"- conBody_{sid}:", "    Control: GroupContainer@1.5.0", "    Variant: AutoLayout", "    Properties:",
             "      LayoutDirection: =LayoutDirection.Vertical", "      LayoutOverflowY: =LayoutOverflow.Scroll",
             "      LayoutAlignItems: =LayoutAlignItems.Stretch",
             "      X: =0", f"      Y: =If({PH}, 154, {Y0})", "      Width: =Parent.Width", "      Height: =Parent.Height - Self.Y",
             "    Children:"]
    outer += ["      " + l if l else l for l in inner]
    return "\n".join(outer)


def responsive_children(sid, header_strs, children, cfg):
    hdr = [Item(s) for s in header_strs]
    navs = [i for i in hdr if i.name.startswith("btnNav")]
    others = header_items([i for i in hdr if not i.name.startswith("btnNav")])
    top, body, phone_total, wide_total = layout(children, cfg.get("splits", ()), cfg.get("first", ()), cfg.get("last", ()))
    apply_body(body)
    for it in body:
        apply_gallery(it)
    for it in top:
        # small controls placed beside the page title (for example Refresh)
        it.set("X", f"Parent.Width - {int(1366 - it.x)}")
        it.set("Y", f"If({PH}, 112, {int(it.y)})")
    out = [i.text() for i in others if not i.name.startswith("lblTitle_")]
    out.append(nav_container(sid, navs))
    out += [i.text() for i in others if i.name.startswith("lblTitle_")]
    out += [i.text() for i in top]
    out.append(body_container(sid, body, phone_total, wide_total))
    return out
