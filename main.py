import streamlit as st
import pandas as pd
import smtplib
from email.mime.text import MIMEText
import time
import re

st.set_page_config(page_title="Outreach Pro SaaS", page_icon="🚀", layout="centered")

st.title("🚀 Outreach Engine SaaS")
st.write("Upload your CSV and launch automated cold outreach instantly.")

# Sidebar Auth Configuration
st.sidebar.header("🔑 SMTP Settings")
sender_email = st.sidebar.text_input("Sender Email")
app_password = st.sidebar.text_input("App Password", type="password")

uploaded_file = st.file_uploader("Upload Leads CSV", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    email_cols = [col for col in df.columns if 'email' in col.lower()]
    
    if email_cols:
        email_col = st.selectbox("Select Email Column", df.columns, index=df.columns.get_loc(email_cols[0]))
        name_col = st.selectbox("Select Name Column (Optional)", ["None"] + list(df.columns))
        
        regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        valid_rows = df[df[email_col].astype(str).str.strip().str.match(regex, na=False)]
        st.success(f"Loaded {len(valid_rows)} valid email leads.")

subject = st.text_input("Email Subject", value="Quick Question")
body = st.text_area("Email Body", value="Hello,\n\nI wanted to connect regarding your services.", height=150)

if st.button("🚀 Start Outreach Campaign"):
    if not sender_email or not app_password:
        st.error("Please enter credentials in the sidebar.")
    elif uploaded_file is None:
        st.error("Please upload a CSV file.")
    else:
        success, fail = 0, 0
        progress = st.progress(0)
        send_list = valid_rows.head(50)
        total = len(send_list)
        
        try:
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.ehlo()
            server.starttls()
            server.login(sender_email.strip(), app_password.strip())
            
            for index, row in send_list.reset_index().iterrows():
                recipient = str(row[email_col]).strip()
                msg_body = body
                
                if name_col != "None" and pd.notna(row[name_col]):
                    msg_body = msg_body.replace("Hello,", f"Hello {str(row[name_col]).strip()},")
                
                msg = MIMEText(msg_body, 'plain', 'utf-8')
                msg['Subject'] = subject
                msg['From'] = sender_email.strip()
                msg['To'] = recipient
                
                try:
                    server.sendmail(sender_email.strip(), recipient, msg.as_string())
                    success += 1
                    time.sleep(3)
                except Exception:
                    fail += 1
                
                progress.progress((index + 1) / total)
                
            server.quit()
            st.balloons()
            st.success(f"Campaign Finished! Sent: {success} | Failed: {fail}")
            
        except Exception as e:
            st.error(f"Authentication Error: {e}")