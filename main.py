from fastapi import FastAPI, HTTPException
import gspread
from google.oauth2.service_account import Credentials
from typing import Optional
import os, json

# =========================
# CONFIG
# =========================
SPREADSHEET_NAME = "Bao List"   # EXACT Google Sheet name

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# =========================
# =========================
# GOOGLE AUTH (SAFE FOR LOCAL + RAILWAY)
# =========================
sheet = None

service_account_json = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")

if service_account_json:
    try:
        service_account_info = json.loads(service_account_json)

        creds = Credentials.from_service_account_info(
            service_account_info,
            scopes=SCOPES
        )

        client = gspread.authorize(creds)
        sheet = client.open(SPREADSHEET_NAME).sheet1

        print("✅ Google Sheet connected successfully")

    except Exception as e:
        print("❌ Google Sheet connection failed:", e)
else:
    print("⚠️ GOOGLE_SERVICE_ACCOUNT_JSON not set. Running without Google Sheets.")

# =========================
# FASTAPI APP
# =========================
app = FastAPI(title="Block Contact API")

# =========================
# HEALTH CHECK
# =========================
@app.get("/")
def home():
    return {"status": "API running successfully"}

# =========================
# READ ALL DATA
# =========================
@app.get("/read")
def read_all():
    if sheet is None:
        raise HTTPException(status_code=500, detail="Google Sheet not connected")

    data = sheet.get_all_records()
    return {
        "count": len(data),
        "data": data
    }

# =========================
# ✅ FILTER BY BLOCK (MAIN ENDPOINT)
# =========================
@app.get("/block/{block_name}")
def get_by_block_only(block_name: str):
    if sheet is None:
        raise HTTPException(status_code=500, detail="Google Sheet not connected")

    data = sheet.get_all_records()

    result = [
        row for row in data
        if row.get("BlockName", "").strip().upper()
        == block_name.strip().upper()
    ]

    return {
        "block": block_name,
        "count": len(result),
        "data": result
    }

# =========================
# FILTER BY DISTRICT
# =========================
@app.get("/district/{dist_name}")
def get_by_district(dist_name: str):
    if sheet is None:
        raise HTTPException(status_code=500, detail="Google Sheet not connected")

    data = sheet.get_all_records()

    result = [
        row for row in data
        if row.get("DistName", "").strip().upper()
        == dist_name.strip().upper()
    ]

    return {
        "district": dist_name,
        "count": len(result),
        "data": result
    }

# =========================
# ADD NEW ROW (OPTIONAL)
# =========================
@app.post("/add")
def add_record(
    DistName: str,
    BlockName: str,
    Name: str,
    Mobileno: str,
    Email: Optional[str] = ""
):
    if sheet is None:
        raise HTTPException(status_code=500, detail="Google Sheet not connected")

    sheet.append_row([
        DistName,
        BlockName,
        Name,
        Mobileno,
        Email
    ])

    return {
        "message": "Record added successfully",
        "data": {
            "DistName": DistName,
            "BlockName": BlockName,
            "Name": Name,
            "Mobileno": Mobileno,
            "Email": Email
        }
    }
