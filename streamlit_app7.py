#st.multiselect

import streamlit as st

st.header('st.multiselect')

options = st.multiselect(
    'What are your favorite programming languages?',
    ['Python', 'JavaScript', 'Java', 'C#', 'C++', 'Ruby', 'Go', 'Swift', 'Kotlin', 'PHP'],
    ['Python', 'JavaScript']
)
st.write('You selected:', options)