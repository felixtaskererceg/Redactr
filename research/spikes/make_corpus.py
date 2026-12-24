"""SPIKE ONLY: small synthetic corpus with ground truth, for feasibility measurement.

Every person, address, number and event is invented. Mentions are marked up as [[id|surface text]].
Outputs: digital PDF, ground-truth JSON (points, origin top-left), and degraded page images.
"""
import json
import pathlib
import random
import sys

import cv2
import numpy as np
import pypdfium2 as pdfium
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

OUT = pathlib.Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
FONTS = {"times": "times.ttf", "arial": "arial.ttf", "cour": "cour.ttf", "calibri": "calibri.ttf", "arialbd": "arialbd.ttf"}
for k, f in FONTS.items():
    pdfmetrics.registerFont(TTFont(k, rf"C:\Windows\Fonts\{f}"))

W, H = A4

PAGES = [
    ("statement", "times", 11.5, """NEW ZEALAND POLICE - STATEMENT OF WITNESS
Statement of: [[p1|Hēmi Paraone-Whitlock]]
Date: 14 March 2023    Taken by: Constable [[p2|Rebecca Sandilands]]
~
My full name is [[p1|Hēmi Tāwhiri Paraone-Whitlock]]. I was born on [[d1|3 July 1987]] and I live at [[a1|14B Kōwhai Terrace, Ōtaki]].
I have known [[p3|Tāne Māhuika-Rolleston]] for about six years. We used to work together at the freezing works. I would describe [[p3|Tāne]] as a friend. I also know his partner, [[p4|Ngaire Kererū]], who I have met on three or four occasions.
On the evening of Saturday 11 March 2023 I was at home when [[p3|Mr Māhuika-Rolleston]] telephoned me on [[n1|021 555 0143]]. He sounded upset. He told me that [[p5|Āpirana Te Whāiti]] had come around to the house and that there had been an argument about money.
I drove to the address and arrived at about 9.40 pm. [[p4|Ngaire]] was standing in the driveway. She said that [[p5|Āpirana]] had already left in a silver station wagon, registration [[v1|KQZ417]].
I did not see any injuries on [[p3|Tāne]] that night. I stayed for about an hour and then drove home. I have not spoken to [[p5|Te Whāiti]] since that date.
I confirm the truth and accuracy of this statement. I make the statement with the knowledge that it is to be used in court proceedings."""),
    ("form", "arial", 10, """VICTIM / COMPLAINANT DETAILS          FILE NO: 230311/4821
~
Surname:  [[p4|KERERŪ]]            Given names:  [[p4|Ngaire Marama]]
Date of birth:  [[d2|22/09/1991]]        Gender:  Female
Address:  [[a2|Flat 3, 208 Rātā Street, Waitōtara]]
Mobile:  [[n2|027 555 0168]]          Email:  [[e1|n.kereru@example.co.nz]]
Occupation:  Teacher aide            Employer:  Not stated
Next of kin:  [[p6|Margaret O'Shaughnessy]]      Relationship:  Aunt
~
OFFENDER DETAILS
Surname:  [[p5|TE WHĀITI]]          Given names:  [[p5|Āpirana John]]
Alias:  [[p5|AJ]], [[p5|Appy]]          Date of birth:  [[d3|08/01/1979]]
Vehicle:  Silver station wagon         Registration:  [[v1|KQZ 417]]
Driver licence:  [[l1|DK482913]]
~
Remarks: [[p4|KERERU, N M]] does not consent to her address being released. Safety plan in place with [[p6|Mrs O'Shaughnessy]]."""),
    ("jobsheet", "cour", 10, """JOB SHEET        OFFICER: [[p2|SANDILANDS R]]     DATE: 12/03/23
~
0815  Commenced duty. Briefed by Sgt [[p7|Faleolo Tuimavave]].
0850  Phone call to [[p4|Ngaire KERERU]] on [[n2|0275550168]]. No reply.
0910  Spoke to neighbour [[p8|Xiu Ying Zhang]] at 206 Rata
      Street. States she heard male voices from
      about 2100 hrs. Unable to identify.
0945  CCTV request made to dairy, cnr Rata St.
1020  [[p5|TE WHAITI]] located at [[a3|77 Domain Road, Pātea]].
      Advised of rights. Declined to comment.
1105  Vehicle [[v1|KQZ417]] seized. Exhibit [[p2|RS]]/03.
1130  [[p3|MAHUIKA-ROLLESTON]] interviewed at station.
      Statement taken by Const [[p9|Arjun Krishnamurthy]].
1245  Email to [[p4|N Kereru]] re support services.
1400  File to Sgt [[p7|Tuimavave]] for review."""),
    ("letter", "calibri", 11, """Medical Report - Private and Confidential
~
Re: [[p3|Tāne Māhuika-Rolleston]], DOB [[d4|17 November 1985]], NHI [[h1|ZZZ0016]]
~
Dear Counsel,
Thank you for your letter regarding the above patient. [[p3|Mr Mahuika-Rolleston]] attended the after-hours clinic on 12 March 2023 accompanied by [[p4|Ms Kererū]]. He reported pain in his left shoulder following an altercation the previous evening.
On examination there was bruising over the left deltoid and a superficial abrasion to the right forearm measuring 4 cm. There was full range of movement. No fracture was seen on X-ray. [[p3|Tane]] was given simple analgesia and advised to return if symptoms worsened.
I next saw [[p3|T Māhuika-Rolleston]] on 2 April 2023. He was anxious and described poor sleep. I referred him to a counsellor, [[p10|Siobhán Fitzgibbon-Lee]], and he has since attended four sessions. His mother, [[p11|Whetūmārama Māhuika]], has been supporting him at home.
In my opinion the injuries are consistent with the account given. I would be happy to provide further information if that would assist.
~
Yours sincerely
[[p12|Dr Anselm Vaughan-Pōtiki]]
General Practitioner"""),
    ("history", "arial", 9, """CRIMINAL AND TRAFFIC HISTORY REPORT          PRINTED: 15/03/2023
~
Name: [[p5|TE WHAITI, Apirana John]]        PRN: [[r1|2204817]]
Known as: [[p5|TE WHAITI, AJ]]; [[p5|WHAITI, John]]
~
Date          Court             Offence                          Result
04/05/2009    Hāwera DC        Careless driving                 Fined $350
19/11/2012    Whanganui DC     Common assault                   Community work 80 hrs
02/08/2016    Hāwera DC        Wilful damage                    Reparation $1,240
27/02/2020    Whanganui DC     Driving while disqualified       6 mths disq
~
Associates noted:
[[p13|TAUFA'ASAU, Sione]]   Address: [[a4|5 Miro Place, Pātea]]
[[p3|MAHUIKA-ROLLESTON, Tane]]   Address: [[a5|9 Tūī Grove, Waitōtara]]
[[p14|BLACKBURN-HĀPAI, Kiri]]   Address: Unknown
~
Bail conditions: Not to contact [[p4|Ngaire KERERU]] or [[p3|Tane MAHUIKA-ROLLESTON]] directly or indirectly. Reside at [[a3|77 Domain Road, Patea]]."""),
    ("email", "times", 10.5, """From: [[p9|Arjun Krishnamurthy]]
To: [[p2|Rebecca Sandilands]]
Subject: Disclosure queries - [[p5|Te Whāiti]]
~
Hi [[p2|Bec]],
Defence counsel has asked for the 111 call and for the notebook entries from the night. I have told them that the caller, [[p8|Ms Zhang]], does not wish to be identified. Can you please check whether [[p8|Xiu Ying]] signed the notebook, and whether [[p7|Sergeant Tuimavave]] has the original?
They have also asked about a person called [[p14|Kiri]]. I think this is [[p14|Kiri Blackburn-Hāpai]], who used to flat with [[p4|Ngaire]] on [[a2|Rātā Street]]. She may have seen the silver wagon earlier that week. Her number is [[n3|(06) 555 0192]].
Last thing - the name of the young person must come out before anything is served. She is [[p15|Maia]] in the notes on page 4, and [[p15|M. Māhuika]] on page 6. Her school also needs to come out.
Regards
[[p9|Arjun]]"""),
]


def layout(name, font, size, body):
    """Greedy word wrap. Returns list of placed words: text, x, baseline_y(top origin), width, entity id."""
    words = []
    x0, x1, y = 62.0, W - 58.0, 70.0
    lead = size * 1.42
    space = pdfmetrics.stringWidth(" ", font, size)
    for para in body.split("\n"):
        if para == "~":
            y += lead * 0.7
            continue
        toks, i, ent, buf = [], 0, None, ""
        # tokenise into (text, ent) with explicit runs of spaces preserved
        import re
        pos = 0
        for m in re.finditer(r"\[\[(\w+)\|(.+?)\]\]", para):
            toks.append((para[pos:m.start()], None))
            toks.append((m.group(2), m.group(1)))
            pos = m.end()
        toks.append((para[pos:], None))
        # glue: build char stream with entity tags, then split at spaces
        stream = [(c, e) for t, e in toks for c in t]
        x = x0
        cur = []
        def flush(cur, x, y):
            if not cur:
                return x, y
            text = "".join(c for c, _ in cur)
            w = pdfmetrics.stringWidth(text, font, size)
            if x + w > x1 and x > x0:
                x, y = x0, y + lead
            # split word by entity so punctuation is excluded from the entity box
            sx = x
            run, re_ = "", cur[0][1]
            for c, e in cur + [(None, "END")]:
                if e != re_ or c is None:
                    rw = pdfmetrics.stringWidth(run, font, size)
                    words.append({"t": run, "x": sx, "y": y, "w": rw, "e": re_, "size": size})
                    sx += rw
                    run, re_ = "", e
                if c is not None:
                    run += c
            words[-1]["space_after"] = True
            return x + w, y
        for c, e in stream:
            if c == " ":
                x, y = flush(cur, x, y)
                cur = []
                x += space
            else:
                cur.append((c, e))
        x, y = flush(cur, x, y)
        y += lead
    return words


def make_pdf(path, pages):
    c = canvas.Canvas(str(path), pagesize=A4)
    gt = []
    for name, font, size, body in pages:
        ws = layout(name, font, size, body)
        for w in ws:
            c.setFont(font, size)
            c.drawString(w["x"], H - w["y"], w["t"])
        if name == "form":
            c.setLineWidth(0.6)
            c.rect(54, H - 400, W - 108, 345)
        c.showPage()
        asc, desc = 0.74 * size, 0.22 * size
        gt.append({"name": name, "w": W, "h": H, "words": [
            {**w, "box": [w["x"], w["y"] - asc, w["x"] + w["w"], w["y"] + desc]} for w in ws if w["t"]]})
    c.save()
    return gt


def rot(img, deg, border):
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0)
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=border), M


def degrade(gray, kind, rng):
    """gray uint8 at 300 dpi -> (img, dpi, 2x3 affine from 300dpi px to output px)."""
    I = np.float32([[1, 0, 0], [0, 1, 0]])
    if kind == "clean300":
        return gray, I
    if kind == "scan300":
        g, M = rot(gray, 0.7, 255)
        g = cv2.GaussianBlur(g, (0, 0), 0.9)
        g = np.clip(235 - (255 - g.astype(np.float32)) * 0.80 + rng.normal(0, 7, g.shape), 0, 255).astype(np.uint8)
        g = cv2.imdecode(cv2.imencode(".jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 55])[1], 0)
        return g, M.astype(np.float32)
    if kind == "poor200":
        s = 200 / 300
        g, M = rot(gray, -1.6, 255)
        g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        g = cv2.GaussianBlur(g, (0, 0), 0.95)
        shade = np.linspace(0, 45, g.shape[1], dtype=np.float32)[None, :]
        g = np.clip(205 - (255 - g.astype(np.float32)) * 0.52 - shade + rng.normal(0, 13, g.shape), 0, 255).astype(np.uint8)
        g = cv2.imdecode(cv2.imencode(".jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 28])[1], 0)
        return g, (np.float32([[s, 0], [0, s]]) @ M).astype(np.float32)
    if kind == "photocopy":
        s = 200 / 300
        g, M = rot(gray, 1.1, 255)
        g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        for _ in range(3):  # generations of blur + noise + threshold
            f = cv2.GaussianBlur(g, (0, 0), 0.75).astype(np.float32) + rng.normal(0, 26, g.shape)
            g = np.where(f > 150, 255, 0).astype(np.uint8)
        sp = rng.random(g.shape)
        g[sp < 0.0012] = 0
        for _ in range(4):
            x = rng.integers(0, g.shape[1] - 3)
            g[:, x:x + 1] = np.where(rng.random((g.shape[0], 1)) < 0.55, 0, g[:, x:x + 1])
        return g, (np.float32([[s, 0], [0, s]]) @ M).astype(np.float32)
    if kind == "rot90":
        h, w = gray.shape
        return cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE), np.float32([[0, -1, h - 1], [1, 0, 0]])
    raise ValueError(kind)


if __name__ == "__main__":
    pdf = OUT / "digital.pdf"
    gt = make_pdf(pdf, PAGES)
    doc = pdfium.PdfDocument(str(pdf))
    k = 300 / 72
    variants = ["clean300", "scan300", "poor200", "photocopy", "rot90"]
    for i, page in enumerate(doc):
        base = page.render(scale=k, grayscale=True).to_numpy().squeeze()
        for v in variants:
            rng = np.random.default_rng(1000 * i + variants.index(v))
            img, M = degrade(base, v, rng)
            cv2.imencode(".png", img)[1].tofile(str(OUT / f"{i}_{v}.png"))
            gt[i].setdefault("affine", {})[v] = M.tolist()
    (OUT / "gt.json").write_text(json.dumps(gt, ensure_ascii=False), encoding="utf-8")
    ents = sum(1 for p in gt for w in p["words"] if w["e"])
    print(f"pages={len(gt)} words={sum(len(p['words']) for p in gt)} entity-words={ents} variants={variants}")
