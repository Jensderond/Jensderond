#!/usr/bin/env python3
"""Draws pulse-light.svg and pulse-dark.svg: one heartbeat for each week of contributions. Needs `gh`."""
import json, subprocess
from pathlib import Path

USER = "Jensderond"
THEMES = {
    "light": dict(bg="#fff6f4", bg2="#ffe4df", grid="#f3b9b0", ink="#2a1215", muted="#7d4a4a", line="#2a1215", hot="#e5173f", accent="#e5173f"),
    "dark": dict(bg="#14080c", bg2="#2b0c15", grid="#6b1f2e", ink="#fff3f1", muted="#d79a9f", line="#ff4d63", hot="#fff3f1", accent="#ff4d63"),
}
W, H, BASE, PEAK, PAD = 880, 360, 300, 142, 28
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

query = ('{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions '
         'weeks{contributionDays{contributionCount}}}}}}' % USER)
out = subprocess.run(["gh", "api", "graphql", "-f", "query=" + query],
                     check=True, capture_output=True, text=True).stdout
calendar = json.loads(out)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in calendar["weeks"]]

# The square root keeps quiet weeks visible next to very busy ones.
step, top = W / len(weeks), max(max(weeks), 1) ** .5
path = f"M0 {BASE}"
for i, n in enumerate(weeks):
    x, h = i * step, PEAK * n ** .5 / top
    for dx, dy in ((.16, 0), (.26, .07), (.36, 0), (.42, -.09), (.52, 1), (.63, -.2), (.70, 0), (.84, .12), (.96, 0)):
        path += f"L{x + dx * step:.1f} {BASE - dy * h:.1f}"
path += f"L{W} {BASE}"

for theme, c in THEMES.items():
    Path(f"pulse-{theme}.svg").write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" role="img" aria-label="Jens de Rond: one heartbeat for each week of contributions">
<style>.sweep{{opacity:0}}@media (prefers-reduced-motion:no-preference){{.sweep{{opacity:1;animation:s 7s linear infinite}}@keyframes s{{from{{stroke-dashoffset:120}}to{{stroke-dashoffset:-1000}}}}}}</style>
<defs>
<radialGradient id="bg" cx=".8" cy="1" r="1"><stop stop-color="{c['bg2']}"/><stop offset="1" stop-color="{c['bg']}"/></radialGradient>
<pattern id="s" width="11" height="11" patternUnits="userSpaceOnUse"><path d="M11 0H0V11" fill="none" stroke="{c['grid']}" stroke-width=".5" opacity=".45"/></pattern>
<pattern id="l" width="55" height="55" patternUnits="userSpaceOnUse"><path d="M55 0H0V55" fill="none" stroke="{c['grid']}" opacity=".6"/></pattern>
<linearGradient id="f" x2="0" y2="1"><stop offset=".3" stop-color="#000"/><stop offset=".55" stop-color="#fff"/></linearGradient>
<mask id="m"><path d="M0 0H{W}V{H}H0z" fill="url(#f)"/></mask>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)">
<path d="M0 0H{W}V{H}H0z" fill="url(#bg)"/>
<g mask="url(#m)"><path d="M0 0H{W}V{H}H0z" fill="url(#s)"/><path d="M0 0H{W}V{H}H0z" fill="url(#l)"/></g>
<g fill="none" stroke-linejoin="round" stroke-linecap="round">
<path d="{path}" stroke="{c['line']}" stroke-width="2.2"/>
<path class="sweep" d="{path}" pathLength="1000" stroke-dasharray="120 2000" stroke="{c['hot']}" stroke-width="4"/>
</g>
<g font-family="{SANS}"><text x="{PAD}" y="82" font-size="68" font-weight="800" letter-spacing="-2.5" fill="{c['ink']}">Jens de Rond</text>
<text x="{PAD}" y="122" font-size="23" fill="{c['muted']}">I build small, fast tools and find out why websites are slow.</text></g>
<g font-family="{MONO}" fill="{c['muted']}"><text x="{W - PAD}" y="66" font-size="46" font-weight="700" text-anchor="end" fill="{c['accent']}">{calendar['totalContributions']:,}</text>
<text x="{W - PAD}" y="90" font-size="15" text-anchor="end">contributions in a year</text>
<text x="{PAD}" y="{H - 16}" font-size="14">one beat per week, as tall as that week was busy</text></g>
</g></svg>
""")
print(len(weeks), "weeks,", calendar["totalContributions"], "contributions")
