"""Get injury and availability news from Fantasy Premier League and save it as injuries.json."""
import json, re, urllib.request, datetime

URL = "https://fantasy.premierleague.com/api/bootstrap-static/"
STATUS = {"d": "Doubtful", "i": "Injured", "s": "Suspended", "u": "Unavailable"}

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (team-tracker)"})
data = json.load(urllib.request.urlopen(req, timeout=60))
teams = {t["id"]: t["name"] for t in data["teams"]}
out = {}
for p in data["elements"]:
    if p.get("status") not in STATUS:
        continue
    if re.search(r"joined|departed|left the club|on loan|transfer", p.get("news") or "", re.I):
        continue  # player has left the club, not injured
    out.setdefault(teams[p["team"]], []).append({
        "name": f'{p.get("first_name","")} {p.get("second_name","")}'.strip(),
        "short": p.get("web_name"),
        "status": STATUS[p["status"]],
        "news": p.get("news") or "",
        "chance": p.get("chance_of_playing_next_round"),
        "added": p.get("news_added"),
    })
for v in out.values():
    v.sort(key=lambda x: (x["chance"] is not None, x["chance"] or 0))
json.dump({"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes"),
           "teams": dict(sorted(out.items()))}, open("injuries.json", "w"), indent=1)
print(sum(len(v) for v in out.values()), "players")
