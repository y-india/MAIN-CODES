#st.file_uploader
# st.file_uploader displays a file uploader widget


import pandas as pd
import streamlit as st



st.title("st.file_uploader")

st.subheader('Input Excel File')

uploaded_file = st.file_uploader("choose a file")


if uploaded_file is not None :
    df = pd.read_excel(uploaded_file)
    st.subheader('DataFrame')
    st.write(df)
    st.subheader('descriptive stats.')
    st.write(df.describe())


else :
    st.info('☝️ Upload a excel file')

 

