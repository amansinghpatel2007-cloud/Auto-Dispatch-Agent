import streamlit as st
import random
from datetime import date, datetime
from zoneinfo import ZoneInfo
from supabase import create_client

st.set_page_config(page_title="Cafe Welcome Offer", page_icon="☕", layout="centered")
supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

# Fetch cafe settings & timings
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

with st.form("customer_form"):
    name = st.text_input("Your Name", placeholder="e.g., Rohan Verma")
    phone = st.text_input("WhatsApp Number (10 digits)", placeholder="e.g., 9876543210")
    dob = st.date_input("Date of Birth", min_value=date(1950, 1, 1), max_value=date.today())
    opted_in = st.checkbox("Send me birthday & festival offers on WhatsApp", value=True)
    submitted = st.form_submit_button("Unlock My Discount 🎉")

if submitted:
    digits = "".join(filter(str.isdigit, phone))
    if len(digits) == 10:
        digits = "91" + digits

    if not name.strip() or len(digits) != 12:
        st.error("Please enter your name and a valid 10-digit WhatsApp number.")
    else:
        existing = supabase.table("customers").select("*").eq("phone", digits).execute()
        
        if existing.data:
            st.info(f"Welcome back, {existing.data[0]['name']}! You are already registered for Birthday & Festival treats.")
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
