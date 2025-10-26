#st.write

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.header("st.write")

#example 1
st.subheader("display words")
st.write('Hello, *World!* :sunglasses:')

#example 2
st.subheader("display numbers")
st.write(1234)

#example 3
dataset = pd.read_csv(r"D:\STREAMLIT\2025-10-23T11-47_export.csv")
st.subheader("display dataframe")
df = pd.DataFrame(dataset)
st.write(df)

#example 4
st.write("Below is a dataframe" , df , "Above is the dataframe")


#example 5
st.subheader("display plotting graph")
x_axis = ['A', 'B', 'C', 'D ', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P']

y_axis = [5, 7, 3, 8, 4, 6, 9, 2, 4, 7, 1, 5, 6, 8, 4, 7]

def graph():
    plt.plot(x_axis, y_axis)
    plt.xlabel('X Axis')
    plt.ylabel('Y Axis')
    plt.title('Simple Line Plot')
    return plt
st.write("Below is a simple line plot")
st.pyplot(graph())
st.write("above is the simple line plot")

plt.show()