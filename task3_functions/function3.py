import html as html_text
from datetime import date

# Function: save the dashboard as one static HTML file, the evidence that the dashboard works
#           (the project asks for an HTML or PDF copy of the dashboard: Rogissart_dashboard.html)
# Input: figures (dict) -> {tab name (str): (plotly Figure, description (str))}, same as build_dashboard(),
#        members (list of str) -> team members (first one = leader), dataset_name (str), dataset_url (str),
#        kpis (dict or None) -> headline numbers, file_path (str) -> name of the HTML file to write
# Output: file_path (str) -> path of the HTML file (it opens in any browser, also offline)

def export_dashboard_html(figures, members, dataset_name, dataset_url="", kpis=None,
                          file_path="Rogissart_dashboard.html"):
    esc = html_text.escape                                     # protects special characters such as "<" or "&"

    # 1. Header and KPI cards, same content as the Dash layout
    team = "<b>" + esc(members[0]) + " (team leader)</b>" + "".join(", " + esc(m) for m in members[1:])
    cards = "".join(f'<div class="card"><div class="lbl">{esc(k)}</div><div class="val">{esc(v)}</div></div>'
                    for k, v in (kpis or {}).items())

    # 2. One section per query. plotly.js is embedded once (first figure) so the file works without internet
    sections = ""
    for i, (name, (fig, description)) in enumerate(figures.items()):
        plot = fig.to_html(full_html=False, include_plotlyjs=(i == 0))
        sections += f'<section><h2>{esc(name)}</h2><p>{esc(description)}</p>{plot}</section>\n'

    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>SNCF TGV punctuality dashboard</title>
<style>
 body {{font-family: Arial, sans-serif; background: #f5f5f7; padding: 20px; margin: 0;}}
 h1 {{color: #a1006b; margin: 0;}}
 .kpis {{display: flex; gap: 12px; flex-wrap: wrap; margin: 16px 0;}}
 .card, section {{background: white; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,.12);}}
 .card {{padding: 12px 16px; flex: 1; min-width: 140px;}}
 .lbl {{font-size: 13px; color: #666;}} .val {{font-size: 24px; font-weight: bold;}}
 section {{padding: 12px 16px; margin-bottom: 16px;}} section p {{max-width: 1000px;}}
 .note {{color: #888; font-size: 12px;}}
</style></head><body>
<h1>SNCF TGV punctuality - KDD dashboard</h1>
<p>Dataset: <a href="{esc(dataset_url)}">{esc(dataset_name)}</a></p>
<p>Team: {team}</p>
<div class="kpis">{cards}</div>
{sections}
<p class="note">Static export of the Dash dashboard, generated on {date.today():%d %B %Y}. The charts stay interactive (zoom, hover).</p>
</body></html>"""

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"[OK] Dashboard exported to {file_path}")
    return file_path
