"""Build assets/contributions.svg (cream card, blue squares) from the GitHub contribution calendar."""
import datetime, json, os, sys, urllib.request

USER = os.environ.get("GH_USER", "aayu1125")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], cal["weeks"]

def build(total, weeks):
    levels = ["#f5e3c4", "#bfdbfe", "#60a5fa", "#2563eb", "#1e3a8a"]
    mx = max([d["contributionCount"] for w in weeks for d in w["contributionDays"]] + [1])
    def lvl(c):
        if c == 0: return 0
        r = c / mx
        return 1 if r <= .25 else 2 if r <= .5 else 3 if r <= .75 else 4
    cell, gap, left, top = 12, 3, 38, 46
    width = left + len(weeks) * (cell + gap) + 20
    height = top + 7 * (cell + gap) + 18
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" rx="22" fill="#fffaf2"/>',
           f'<text x="18" y="24" font-family="Georgia,serif" font-weight="bold" font-size="14" fill="#1e3a8a">{total} contributions in the last year</text>']
    last = None
    for x, w in enumerate(weeks):
        days = w["contributionDays"]
        m = datetime.date.fromisoformat(days[0]["date"]).strftime("%b")
        if m != last and x < len(weeks) - 2:
            out.append(f'<text x="{left + x*(cell+gap)}" y="{top-8}" font-family="Georgia,serif" font-size="10" fill="#475569">{m}</text>')
            last = m
        for d in days:
            y = top + d["weekday"] * (cell + gap)
            out.append(f'<rect x="{left + x*(cell+gap)}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{levels[lvl(d["contributionCount"])]}"><title>{d["date"]}: {d["contributionCount"]}</title></rect>')
    for name, wd in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        out.append(f'<text x="8" y="{top + wd*(cell+gap) + 10}" font-family="Georgia,serif" font-size="10" fill="#475569">{name}</text>')
    out.append("</svg>")
    return "\n".join(out)

if __name__ == "__main__":
    total, weeks = fetch()
    os.makedirs("assets", exist_ok=True)
    open("assets/contributions.svg", "w").write(build(total, weeks))
    print("ok", total)
