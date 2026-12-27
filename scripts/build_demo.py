"""Builds docs/index.html: the dashboard plus an in-browser copy of the read and review API."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).parent.parent
with open(ROOT / "data/practice-data.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

SHIM = """<script>
// Demo mode: no server. Changes live in this browser tab and reset on reload.
const DATA=__DATA__, FLOW={pending:["open","closed"],open:["closed"],closed:[]};
window.fetch=async(path,opt={})=>{
  const reply=(code,d)=>({ok:code<400,status:code,json:async()=>structuredClone(d)});
  const url=new URL(path,"http://demo"), parts=url.pathname.split("/").filter(Boolean);
  if(url.pathname==="/api/stats"){const s={total:DATA.length};for(const k in FLOW)s[k]=DATA.filter(r=>r.status===k).length;return reply(200,s)}
  if(parts.length===2){const f=Object.fromEntries(url.searchParams),q=(f.q||"").toLowerCase();
    return reply(200,DATA.filter(r=>r.application_id.toLowerCase().includes(q)&&["status","role","reviewer_role"].every(k=>!f[k]||r[k]===f[k])))}
  const row=DATA.find(r=>r.application_id===parts[2]);
  if(opt.method!=="PATCH")return row?reply(200,row):reply(404,{error:"application not found"});
  if(opt.headers["X-Reviewer-Role"]!=="recruiter")return reply(403,{error:"only a recruiter can change status"});
  const next=JSON.parse(opt.body).status;
  if(!row)return reply(404,{error:"application not found"});
  if(!(next in FLOW))return reply(422,{error:"invalid status: "+next});
  if(!FLOW[row.status].includes(next))return reply(409,{error:`cannot change status from ${row.status} to ${next}`});
  row.status=next;return reply(200,row);
};
</script>
<script>"""

page = (ROOT / "static/index.html").read_text(encoding="utf-8")
assert page.count("<script>") == 1
page = page.replace("<script>", SHIM.replace("__DATA__", json.dumps(rows)))
page = page.replace("<main>", "<main><p><b>Live demo</b> with synthetic data. Runs in your browser; reload to reset.</p>")
(ROOT / "docs/index.html").write_text(page, encoding="utf-8")
print("built docs/index.html with", len(rows), "records")
