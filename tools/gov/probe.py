import json, urllib.request, urllib.parse, datetime
def get(u, n=3000):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "communitea-probe"}), timeout=60)
        b = r.read().decode("utf-8", "replace"); print("##", r.status, u); return b
    except Exception as e:
        print("## ERR", u, e); return ""
today = datetime.date.today().isoformat()
print(get("https://api.us.socrata.com/api/catalog/v1?domains=data.cityofnewyork.us&q=city%20record&limit=5")[:2500])
base = "https://data.cityofnewyork.us/resource/dg92-zbpx.json"
q = lambda p: base + "?" + urllib.parse.urlencode(p)
print(get(q({"$limit": 2, "$order": "start_date DESC"}))[:4000])
print(get(q({"$select": "section_name,count(*)", "$group": "section_name", "$where": f"start_date>='2026-10-01'"})))
print(get(q({"$select": "type_of_notice_description,count(*)", "$group": "type_of_notice_description", "$where": f"start_date>='2026-10-01'", "$limit": 60})))
w = f"section_name like '%Hearing%' AND event_date>='{today}'"
print(get(q({"$select": "agency_name,count(*)", "$group": "agency_name", "$where": w, "$order": "count(*) DESC", "$limit": 80})))
print(get(q({"$where": w, "$limit": 6, "$order": "event_date"}))[:9000])
print(get(q({"$select": "count(*)", "$where": f"event_date>='{today}'"})))
print(get("https://webapi.legistar.com/v1/nyc/events?$top=2")[:800])
print(get("https://legistar.council.nyc.gov/Calendar.aspx")[:300])
print(get("https://geosearch.planninglabs.nyc/v2/search?text=250%20Broadway%20Manhattan&size=1")[:800])
