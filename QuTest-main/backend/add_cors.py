"""
add_cors.py
Run this ONCE from inside the backend/ folder to enable CORS.
Usage:  python add_cors.py
"""
import re, os

path = "main.py"
if not os.path.exists(path):
    print("ERROR: run this script from inside the backend/ folder")
    exit(1)

src = open(path, encoding="utf-8").read()

if "CORSMiddleware" in src:
    print("CORS already configured — nothing to do.")
    exit(0)

cors_import = "from fastapi.middleware.cors import CORSMiddleware\n"
cors_setup  = '''
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
'''

# insert import after the last existing import line
src = re.sub(r'(from routes\.exam_routes.*\n)', r'\1' + cors_import, src)
# insert middleware call after app = FastAPI(...)  block closing paren
src = re.sub(r'(\napp = FastAPI\(.*?\)\n)', lambda m: m.group(0) + cors_setup, src, flags=re.DOTALL)

open(path, "w", encoding="utf-8").write(src)
print("✔  CORS middleware added to main.py")
print("   Restart uvicorn for changes to take effect.")
