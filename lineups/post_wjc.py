#!/usr/bin/env python3
"""World Juniors lineup posts to X, started by hand (workflow "Post World Juniors lineups to X").

Each team gets the same post as the CHL/NCAA ones: three screenshots of the team's page (forwards, defence,
goalies + scratches), the caption given in the CAPTIONS input, and a reply with the topsixhockey.ca link.

  CAPTIONS='{"wjc_canada": "line 1\\nline 2", ...}' python lineups/post_wjc.py preview
      saves the screenshots to preview/wjc/<key>-1.jpg ... and the captions to preview/wjc/captions.json (posts nothing)
  CAPTIONS='{...}' python lineups/post_wjc.py post
      posts each team (needs the four X secrets)
"""
import json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_to_x as X
import shots

OUT = os.path.join(X.ROOT, "preview", "wjc")


def reply_text(key):
    team = {"wjc_canada": "Canada", "wjc_finland": "Finland", "wjc_sweden": "Sweden", "wjc_germany": "Germany",
            "wjc_usa": "USA", "wjc_czechia": "Czechia", "wjc_slovakia": "Slovakia", "wjc_switzerland": "Switzerland",
            "wjc_latvia": "Latvia", "wjc_norway": "Norway"}.get(key, key)
    return "%s lines and the rest of the World Juniors lineups --> topsixhockey.ca" % team


def main(argv):
    mode = argv[0] if argv else "preview"
    caps = json.loads(os.environ.get("CAPTIONS") or "{}")
    if not caps:
        print("No captions given (nothing to post)"); return 0
    creds = X.creds_from_env() if mode == "post" else None
    if mode == "post" and not creds:
        print("The four X secrets are not all set."); return 1
    os.makedirs(OUT, exist_ok=True)
    rc = 0
    with shots.Shooter() as sh:
        for key, text in caps.items():
            imgs = []
            try:     # poster-style pictures; the old screenshots if that fails
                import datetime, re, poster
                src = open(X.INDEX, encoding="utf-8").read()
                m = re.search(r'"%s":(\[[^\]]*\])' % re.escape(key), src)
                col = json.loads(m.group(1))
                head = {"team": col[0], "date": poster.fmt_date(datetime.datetime.now(X.ET).date())}
                imgs = poster.poster_shots(sh, key, head, col)
            except Exception as e:
                print(key, "-> poster pictures failed:", e)
            if len(imgs) not in (3, 4): imgs = sh.shots(key)       # 4 when the scratches get their own picture
            if len(imgs) not in (3, 4):
                print(key, "-> expected 3 or 4 pictures, got", len(imgs)); rc = 1; continue
            if mode == "preview":
                for i, (_n, b) in enumerate(imgs, 1):
                    with open(os.path.join(OUT, "%s-%d.jpg" % (key, i)), "wb") as f:
                        f.write(b)
                print(key, "->", text.replace("\n", " | "))
                continue
            ids = []
            for _n, b in imgs:
                mid, err = X._upload(b, "image/jpeg", creds)
                if err:
                    print(key, "-> upload failed:", err); return 1
                ids.append(mid)
            st, j = X.api("POST", X.API + "/tweets", {"text": text, "media": {"media_ids": ids}}, creds)
            if st not in (200, 201):
                print(key, "-> post failed:", st, json.dumps(j)[:300]); rc = 1; continue
            tid = (j.get("data") or {}).get("id", "")
            print(key, "-> posted", tid)
            time.sleep(3)
            st, j = X.api("POST", X.API + "/tweets", {"text": reply_text(key), "reply": {"in_reply_to_tweet_id": str(tid)}}, creds)
            print("  reply ->", st, (j.get("data") or {}).get("id", ""))
            time.sleep(5)
    if mode == "preview":
        with open(os.path.join(OUT, "captions.json"), "w", encoding="utf-8") as f:
            json.dump(caps, f, ensure_ascii=False, indent=1)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
