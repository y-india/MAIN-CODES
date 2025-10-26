#st.line_chart
"""
Flow of the app:

Create a Pandas DataFrame from numbers randomly generated via NumPy.
Create and display the line chart via st.line_chart() command.
"""


import streamlit as st
import numpy as np
import pandas as pd


st.header('LINE CHART')

# Create a DataFrame with random data
data = pd.DataFrame(
    np.random.randn(20, 3) ,
    columns=['a', 'b', 'c']
)

# Create a line chart
st.line_chart(data)