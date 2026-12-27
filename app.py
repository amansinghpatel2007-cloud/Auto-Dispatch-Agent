import streamlit as st
import random
import urllib.parse
from datetime import date, datetime
from zoneinfo import ZoneInfo
from supabase import create_client

st.set_page_config(page_title="Cafe Welcome Offer", page_icon="☕", layout="centered")
supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

# Your cafe's linked WhatsApp number (with 91 country code, no +)
CAFE_WHATSAPP_NUMBER = "919589542674"

settings = supabase.table("cafe_settings").select("*").eq("id", 1).single().execute().data
now_ist = datetime.now(ZoneInfo("Asia/Kolkata")).time()
open_t = datetime.strptime(settings["open_time"], "%H:%M:%S").time()
close_t = datetime.strptime(settings["close_time"], "%H:%M:%S").time()

is_open = open_t <= now_ist <= close_t
status_badge = "🟢 **Open Now**" if is_open else "🔴 **Currently Closed**"

st.title(f"☕ {settings['cafe_name']}")
st.markdown(f"{status_badge} | 🕒 **Timings:** {settings['timings_display']}")
st.divider()

st.subheader("Unlock 10%–20% OFF Today!")
st.write("Enter your details below to claim your instant discount, plus special treats on your birthday and festivals!")

MONTHS = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12
}

with st.form("customer_form"):
    name = st.text_input("Your Name", placeholder="e.g., Rohan Verma")
    phone = st.text_input("WhatsApp Number (10 digits)", placeholder="e.g., 9876543210")

    st.write("**Date of Birth**")
    col1, col2, col3 = st.columns([1, 1.4, 1.2])
    with col1:
        dob_day = st.selectbox("Day", list(range(1, 32)), index=0)
    with col2:
        dob_month_name = st.selectbox("Month", list(MONTHS.keys()), index=0)
    with col3:
        dob_year = st.selectbox("Year", list(range(date.today().year, 1949, -1)), index=26)

    opted_in = st.checkbox("Send me birthday & festival offers on WhatsApp", value=True)
    submitted = st.form_submit_button("Unlock My Discount 🎉")

if submitted:
    digits = "".join(filter(str.isdigit, phone))
    if len(digits) == 10:
        digits = "91" + digits

    try:
        dob = date(dob_year, MONTHS[dob_month_name], dob_day)
    except ValueError:
        dob = None

    if not name.strip() or len(digits) != 12:
        st.error("Please enter your name and a valid 10-digit WhatsApp number.")
    elif dob is None or dob > date.today():
        st.error("Please select a valid Date of Birth.")
    else:
        existing = supabase.table("customers").select("*").eq("phone", digits).execute()
        
        if existing.data:
            saved_coupon = existing.data[0].get("welcome_coupon", "VIP")
            st.info(f"Welcome back, {existing.data[0]['name']}! You are already registered for Birthday & Festival treats.")
            wa_text = urllib.parse.quote(f"Hi {settings['cafe_name']}! Checking my VIP birthday & festival rewards ☕")
            st.link_button("📲 Tap to Open Cafe Chat on WhatsApp", f"https://wa.me{CAFE_WHATSAPP_NUMBER}?text={wa_text}")
        else:
            discount = random.choice([10, 15, 20])
            coupon_code = f"CAFE{discount}-{random.randint(100, 999)}"
            
            supabase.table("customers").insert({
                "name": name.strip(),
                "phone": digits,
                "dob": str(dob),
                "welcome_coupon": coupon_code,
                "opted_in": opted_in
            }).execute()
            
            st.success(f"🎉 Woohoo {name.strip()}! You unlocked **{discount}% OFF**!")
            st.code(coupon_code, language=None)
            st.caption(f"Show this code at the counter during cafe hours ({settings['timings_display']}).")

            wa_text = urllib.parse.quote(
                f"Hi {settings['cafe_name']}! Activating my coupon {coupon_code} & VIP birthday treats ☕"
            )
            st.link_button(
                "📲 Tap Here to Activate VIP WhatsApp Alerts",
                f"https://wa.me{CAFE_WHATSAPP_NUMBER}?text={wa_text}"
            )
