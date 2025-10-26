import streamlit as st
from datetime import time ,datetime

st.header('st.slider')

#example 1 
st.subheader('slider')

age = st.slider('How old are you?', 0, 130, 17)
st.write("I'm ", age, 'years old')




#example 2 
st.subheader('range slider')
values = st.slider('select a range of values', 0.0, 100.0, (25.0, 75.0))
st.write('values:' , values)






#example 3
st.subheader('range time slider')

default_start = time(11, 30)
default_end = time(12, 30)

appointment = st.slider(f"schedule your appointment:" , value=(default_start, default_end),format="HH:mm")
start, end = appointment

st.write(f"You have an appointment from {start.strftime('%H:%M')} to {end.strftime('%H:%M')}")








#example 4 
st.subheader('datetime slider')
start_time = st.slider("When do you start?", value = datetime(2022, 1, 1, 9, 30), format="MM/DD/YY - HH:mm")
st.write("Start time:" , start_time)



