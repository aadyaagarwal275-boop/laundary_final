import streamlit as st
import pandas as pd
from datetime import datetime
import pytz 
import os
import random
from github_contents import GithubContents

# GitHub Configuration
GITHUB_TOKEN = "aapka_token_yahan_dalein"
GITHUB_REPO = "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"
FILE_PATH = "laundry_records.csv"

# 'token=' likhna zaroori hai
github = GithubContents(repo=GITHUB_REPO, token=GITHUB_TOKEN)

def save_to_github(new_data_df):
    # 1. Pehle GitHub se purani file download karein
    content_encoded, sha = github.read(FILE_PATH)
    
    # 2. Naya data purane data mein jod dein
    old_df = pd.read_csv(pd.compat.StringIO(content_encoded.decode()))
    updated_df = pd.concat([old_df, new_data_df], ignore_index=True)
    
    # 3. Wapas GitHub par upload kar dein
    github.write(
        filepath=FILE_PATH,
        content_bytes=updated_df.to_csv(index=False).encode(),
        sha=sha,
        commit_message="New entry added via Streamlit"
    )

# --- PAGE CONFIG ---
st.set_page_config(page_title="Hostel Laundry Pro", page_icon="👔", layout="wide")

# --- TIMEZONE SETUP (IST) ---
IST = pytz.timezone('Asia/Kolkata')

# --- DATA HANDLING ---
DATA_FILE = "laundry_records.csv"
FB_FILE = "feedback.csv"

def load_data(file, columns):
    if os.path.exists(file):
        try: return pd.read_csv(file)
        except: return pd.DataFrame(columns=columns)
    return pd.DataFrame(columns=columns)

def save_data(df, file):
    df.to_csv(file, index=False)

# Essential Columns
cols = ["Laundry No", "Hostel", "Room", "Phone", "Items Detail", "Total", "Status", "Stains", "Leak", "Instructions", "OTP", "Timestamp"]
df = load_data(DATA_FILE, cols)
fb_df = load_data(FB_FILE, ["Category", "Type", "User", "Message", "Timestamp"])

hostels = ["IRA", "N-Hostel", "Hostel-A", "Hostel-B", "Hostel-C", "Hostel-D", "Hostel-E", "Hostel-G", "Hostel-H", "Hostel-J", "Hostel-K", "Hostel-L", "Hostel-M", "Hostel-O", "Hostel-Q", "Hostel-PG"]

# --- NAVIGATION ---
page = st.sidebar.radio("Go to", ["🏠 Home", "Student Portal", "Staff Portal", "Feedback & Complaints"])

# --- PAGE 0: HOME ---
if page == "🏠 Home":
    st.markdown("""
        <style>
        .hero-box { background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); padding: 60px; border-radius: 25px; color: white; text-align: center; }
        .quote-card { background: rgba(255, 255, 255, 0.1); backdrop-filter: blur(12px); border-radius: 20px; padding: 35px; border: 1px solid rgba(255, 255, 255, 0.3); margin-top: 40px; text-align: center; }
        .quote-text { font-size: 26px; font-weight: 500; color: #ffffff; font-family: 'Georgia', serif; }
        </style>
        <div class="hero-box">
            <h1 style='font-size: 60px;'>👔 Digital Hostel Laundry</h1>
            <p style='font-size: 22px;'>Innovation meeting Sustainability.</p>
        </div>
    """, unsafe_allow_html=True)

    st.write("---")
    fixed_thought = "“Every sheet of paper saved is a tree’s whisper preserved; every digital step forward is a promise to the planet.”"
    st.markdown(f'<div class="quote-card"><h3 style="color: #4A90E2;">✨ Thought of the Day</h3><p class="quote-text">{fixed_thought}</p></div>', unsafe_allow_html=True)

# --- PAGE 1: STUDENT PORTAL ---
elif page == "Student Portal":
    st.title("🔔 Student Portal")
    c1, c2, c3, c4 = st.columns(4)
    s_hostel = c1.selectbox("Hostel", hostels)
    s_no = c2.text_input("Laundry No").strip()
    s_room = c3.text_input("Room No").strip()
    s_phone = c4.text_input("Mobile No").strip()

    if s_no and s_room and s_phone:
        res = df[(df["Laundry No"].astype(str).str.lower() == s_no.lower()) & 
                 (df["Hostel"] == s_hostel) &
                 (df["Room"].astype(str).str.lower() == s_room.lower()) & 
                 (df["Phone"].astype(str).str.strip() == s_phone)]
        
        if not res.empty:
            active = res[res["Status"] != "Collected ✅"]
            if not active.empty:
                idx = active.index[-1]
                curr = active.iloc[-1]
                
                if curr['Status'] == "Ready for Pickup 📦":
                    st.success(f"📍 Status: **{curr['Status']}**")
                    st.balloons()
                    
                    if st.button("Send OTP"):
                        gen_otp = random.randint(1111, 9999)
                        df.at[idx, "OTP"] = gen_otp
                        save_data(df, DATA_FILE)
                        st.session_state['active_otp'] = gen_otp
                        st.warning(f"Verification OTP: {gen_otp}")

                    if 'active_otp' in st.session_state:
                        u_otp = st.text_input("Enter OTP to verify", type="password")
                        if st.button("Verify & Collect"):
                            if str(u_otp) == str(st.session_state['active_otp']):
                                df.at[idx, "Status"] = "Collected ✅"
                                save_data(df, DATA_FILE)
                                st.success("Verified! Status updated to Collected.")
                                del st.session_state['active_otp']
                                st.rerun()
                            else:
                                st.error("Wrong OTP!")
                else:
                    st.info(f"📍 Status: **{curr['Status']}**")
            
            st.write("### 📜 Laundry History")
            st.table(res[["Timestamp", "Total", "Status"]])
        else:
            st.error("No record found. Please check Laundry No, Room, and Mobile.")

# --- PAGE 2: STAFF PORTAL ---
elif page == "Staff Portal":
    st.title("🛠️ Staff Management")
    if st.sidebar.text_input("Passcode", type="password") == "hostel123":
        
        with st.expander("➕ New Entry", expanded=True):
            st.write("**Pre-Entry Inspection**")
            col_s, col_l = st.columns(2)
            
            with col_s:
                s_check = st.radio("Stains Present?", ["No", "Yes"], key="stain_radio")
                s_loc = st.text_input("Where is the stain?", placeholder="e.g. Front of White Shirt") if s_check == "Yes" else "None"
            
            with col_l:
                l_check = st.radio("Color Leak Risk?", ["No", "Yes"], key="leak_radio")
                l_loc = st.text_input("Which cloth might leak?", placeholder="e.g. Red Kurta") if l_check == "Yes" else "No"

            with st.form("entry_form"):
                f1, f2, f3, f4 = st.columns(4)
                h_in = f1.selectbox("Hostel", hostels)
                l_in = f2.text_input("Laundry No")
                r_in = f3.text_input("Room No")
                p_in = f4.text_input("Phone")

                st.write("**Clothes (Max 10)**")
                k1, k2, k3 = st.columns(3)
                j, s = k1.number_input("Pants", 0), k1.number_input("Shirts", 0)
                ts, tw = k2.number_input("T-Shirts", 0), k2.number_input("Towels", 0)
                bs, ot_c = k3.number_input("Bedsheets", 0), k3.number_input("Other Count", 0)
                ot_n = st.text_input("Names of 'Other' items")

                instr = st.text_area("Special Instructions")
                total = j+s+ts+tw+bs+ot_c
                
                if total > 10:
                    st.error(f"❌ Limit Exceeded ({total}/10). Remove items.")
                    st.form_submit_button("Save Entry", disabled=True)
                else:
                    st.metric("Total Items", f"{total}/10")
                    if st.form_submit_button("Save Entry"):
                        summary = f"J:{j}, S:{s}, T:{ts}, Tw:{tw}, B:{bs}, O:{ot_c}({ot_n})"
                        new_row = {
                            "Laundry No": l_in, "Hostel": h_in, "Room": r_in, "Phone": p_in,
                            "Items Detail": summary, "Total": total, "Status": "Processing ⏳",
                            "Stains": s_loc, "Leak": l_loc, "Instructions": instr, "OTP": 0,
                            "Timestamp": datetime.now(IST).strftime("%Y-%m-%d %I:%M %p")
                        }
                        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                        save_data(df, DATA_FILE)
                        st.success("Entry Saved Successfully!")
                        st.rerun()

        st.divider()
        st.subheader("📦 Active Orders")
        # List of orders that are NOT collected yet
        active_list = df[(df["Status"] != "Collected ✅") & (df["Total"] <= 10)]
        
        if active_list.empty:
            st.info("No active orders at the moment.")
        else:
            for i, row in active_list.iterrows():
                with st.expander(f"Order {row['Laundry No']} | {row['Hostel']} | Room {row['Room']}"):
                    col_a, col_b = st.columns([3, 1])
                    col_a.table(pd.DataFrame({
                        "Category": ["Items", "Stains", "Leak", "Instructions"],
                        "Details": [row['Items Detail'], row['Stains'], row['Leak'], row['Instructions']]
                    }))
                    if row["Status"] == "Processing ⏳":
                        if col_b.button("Mark Ready ✅", key=f"btn_{i}"):
                            df.at[i, "Status"] = "Ready for Pickup 📦"
                            save_data(df, DATA_FILE)
                            st.rerun()
                    else:
                        col_b.info("Ready for Pickup")

        # --- NEW SECTION: STAFF HISTORY ---
        st.divider()
        st.subheader("📜 Full Transaction History (Staff Only)")
        if not df.empty:
            # Reversing to show latest first
            st.dataframe(df[::-1], use_container_width=True)
            
            # Simple Statistics for Staff
            st.write("---")
            st.write("**Quick Stats:**")
            st.write(f"✅ Total Orders Processed: {len(df)}")
            st.write(f"⏳ Currently in Wash: {len(df[df['Status'] == 'Processing ⏳'])}")
        else:
            st.write("No records found in history.")

# --- PAGE 3: FEEDBACK ---
elif page == "Feedback & Complaints":
    st.title("💬 Feedback & Complaints")
    with st.form("fb_center"):
        cat = st.selectbox("Type", ["Suggestion 💡", "Complaint ⚠️", "Feedback"])
        msg = st.text_area("Your message...")
        if st.form_submit_button("Submit"):
            new_fb = {
                "Category": cat, "Type": "Student", "User": "Anon", 
                "Message": msg, "Timestamp": datetime.now(IST).strftime("%Y-%m-%d %I:%M %p")
            }
            fb_df = pd.concat([fb_df, pd.DataFrame([new_fb])], ignore_index=True)
            save_data(fb_df, FB_FILE)
            st.success("Thank you for your input!")
    st.dataframe(fb_df, use_container_width=True)