import os
import requests
from datetime import datetime
from zoneinfo import ZoneInfo
from supabase import create_client

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]
WAWP_INSTANCE_ID = os.environ["WAWP_INSTANCE_ID"]
WAWP_ACCESS_TOKEN = os.environ["WAWP_ACCESS_TOKEN"]

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
today_str = today.strftime("%Y-%m-%d")

settings = supabase.table("cafe_settings").select("*").eq("id", 1).single().execute().data
cafe_name = settings["cafe_name"]
timings = settings["timings_display"]

def send_whatsapp_message(to_phone, message_body):
    url = "https://api.wawp.net/v2/send/text"
    payload = {
        "instance_id": WAWP_INSTANCE_ID,
        "access_token": WAWP_ACCESS_TOKEN,
        "chatId": f"{to_phone}@c.us",
        "message": message_body
    }
    res = requests.post(url, json=payload)
    print(f"Sent to {to_phone}: {res.status_code} - {res.text}")

customers = supabase.table("customers").select("name, phone, dob").eq("opted_in", True).execute().data

# 1. Check Birthdays today
for cust in customers:
    dob = datetime.strptime(cust["dob"], "%Y-%m-%d").date()
    if dob.month == today.month and dob.day == today.day:
        msg = (
            f"🎂 Happy Birthday {cust['name']}! "
            f"Celebrate with 20% OFF at {cafe_name} today. "
            f"Visit us between {timings} to claim your treat!"
        )
        send_whatsapp_message(cust["phone"], msg)

# 2. Check Festivals today
festivals = supabase.table("festivals").select("*").eq("festival_date", today_str).execute().data

for fest in festivals:
    for cust in customers:
        msg = (
            f"🎉 Happy {fest['festival_name']}, {cust['name']}! "
            f"Enjoy {fest['discount_offer']} at {cafe_name} today. "
            f"We are open {timings}—see you soon!"
        )
        send_whatsapp_message(cust["phone"], msg)
