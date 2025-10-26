#st.selectbox
"""
Flow of the app:

User selects a color
App prints out the selected color
"""


import streamlit as st

st.header('st.selectbox')

option = st.selectbox(
    'What is your favorite color?',
    ('Blue', 'Red', 'Green', 'Yellow', 'Black', 'White', 'Purple', 'Orange', 'Pink', 'Brown')
    
)

st.write('Your favorite color is:', option)