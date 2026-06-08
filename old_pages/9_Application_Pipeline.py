import streamlit as st
import pandas as pd

from database import (
    get_all_application_records,
    get_all_registered_contacts
)

st.title("📬 Application Pipeline & Contact Registry")

st.write("""
This page tracks every generated application and stores contacted email addresses.
It helps prevent sending multiple emails to the same professor, recruiter, or lab.
""")

st.subheader("Application Records")

records = get_all_application_records()

if records:
    df = pd.DataFrame(records)
    st.dataframe(df, use_container_width=True)
else:
    st.info("No application records saved yet.")

st.subheader("Registered Contacts")

contacts = get_all_registered_contacts()

if contacts:
    df_contacts = pd.DataFrame(contacts)
    st.dataframe(df_contacts, use_container_width=True)
else:
    st.info("No contacts registered yet.")

