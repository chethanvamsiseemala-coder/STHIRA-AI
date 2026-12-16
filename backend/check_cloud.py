import os, sys, httpx
from dotenv import load_dotenv
load_dotenv()
mode = sys.argv[1] if len(sys.argv)>1 else ""
if mode == "ai":
    url = "https://generativelanguage.googleapis.com/v1beta/models"
    headers = {"x-goog-api-key":os.getenv("GEMINI_API_KEY","")}
elif mode == "db":
    url = os.getenv("SUPABASE_URL","").rstrip("/") + "/rest/v1/round1_probe?select=id&limit=1"
    headers = {"apikey":os.getenv("SUPABASE_PUBLISHABLE_KEY","")}
else:
    sys.exit("Use python check_cloud.py ai or python check_cloud.py db")
if not url.startswith("https://") or not all(headers.values()):
    sys.exit("Missing URL or key. Check backend/.env")
try:
    r = httpx.get(url,headers=headers,timeout=15)
    if r.status_code!=200:
        sys.exit(f"Check failed HTTP {r.status_code}. Verify project, key and setup.")
    data = r.json()
except (httpx.HTTPError,ValueError):
    sys.exit("Connection or response error. Check network and provider URL.")
if mode=="db":
    if data != [{"id":1}]: sys.exit("Probe row missing")
    print("PASS Supabase read")
else:
    models=data.get("models",[])
    for method in ["generateContent","embedContent"]:
        names=[m["name"] for m in models if method in m.get("supportedGenerationMethods",[])]
        print(method, names[:4] or "none on first page")
    print("Model discovery only. Generation and embedding quotas still need testing.")
