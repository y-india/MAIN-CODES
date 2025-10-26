# st.session_state

import streamlit as st

st.title("Using st.session_state in Streamlit")




def celcius_to_fahrenheit():
    st.session_state.fahrenheit = (st.session_state.celcius * 9 / 5 )+ 32






def fahrenheit_to_celcius():
    st.session_state.celcius = (st.session_state.fahrenheit - 32) * 5 / 9



st.header("Input")

col1 , spacer , col2 = st.columns([2,1,2])



with col1:
    celcius = st.number_input("Celcius", key="celcius", on_change=celcius_to_fahrenheit)

with col2:
    fahrenheit = st.number_input("Fahrenheit", key="fahrenheit", on_change=fahrenheit_to_celcius)

if st.session_state.celcius == 0 and st.session_state.fahrenheit == 0:
    st.write("Please enter a value to convert")


elif st.session_state.fahrenheit < 97 or st.session_state.celcius < 36:
    st.warning("LOW Temperature!")

elif st.session_state.fahrenheit > 99 or st.session_state.celcius > 37:
    st.warning("HIGH Temperature!")

elif 97 <= st.session_state.fahrenheit <= 99 or 36 <= st.session_state.celcius <= 37:
    st.warning("Normal Temperature")

else :
    st.write("Enter Temperature")

st.header('Output')
st.write("st.session_state object:", st.session_state)
st.write(f"{st.session_state.celcius} °C  =  {st.session_state.fahrenheit} °F")

st.write(f"{st.session_state.fahrenheit} °F  =  {st.session_state.celcius} °C ")




