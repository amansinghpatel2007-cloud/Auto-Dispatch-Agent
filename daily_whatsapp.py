import os
import requests
from datetime import datetime
from zoneinfo import ZoneInfo
from supabase import create_client

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_NUMBER_ID = os.environ["PHONE_NUMBER_ID"]

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
today_str = today.strftime("%Y-%m-%d")

settings = supabase.table("cafe_settings").select("*").eq("id", 1).single().execute().data
cafe_name = settings["cafe_name"]
timings = settings["timings_display"]

def send_whatsapp_template(to_phone, template_name, body_params):
    url = f"https://facebook.com{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to_phone,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": "en"},
            "components": [{
                "type": "body",
                "parameters": [{"type": "text", "text": str(p)} for p in body_params]
            }]
        }
    }
    res = requests.post(url, json=payload, headers=headers)
    print(f"Sent {template_name} to {to_phone}: {res.status_code} - {res.text}")

customers = supabase.table("customers").select("name, phone, dob").eq("opted_in", True).execute().data

for cust in customers:
    dob = datetime.strptime(cust["dob"], "%Y-%m-%d").date()
    if dob.month == today.month and dob.day == today.day:
        send_whatsapp_template(
            to_phone=cust["phone"],
            template_name="birthday_offer",
            body_params=[cust["name"], "20% OFF", cafe_name, timings]
        )

festivals = supabase.table("festivals").select("*").eq("festival_date", today_str).execute().data

for fest in festivals:
    for cust in customers:
        send_whatsapp_template(
            to_phone=cust["phone"],
            template_name="festival_offer",
            body_params=[fest["festival_name"], cust["name"], fest["discount_offer"], cafe_name, timings]
        )
