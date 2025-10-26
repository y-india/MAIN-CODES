#st.progress
#   st.progress displays a progress 
#   bar that updates graphically as the iteration progresses.


import streamlit
import time


streamlit.title('st.progress')

with streamlit.expander('About this App') :
    streamlit.write('You can now display the progress of your calculations in a ' \
    'Streamlit app with the `st.progress` command.')



my_bar = streamlit.progress(0)



for percent_complete in range(100) :
    time.sleep(0.005)
    my_bar.progress(percent_complete + 1)



streamlit.balloons()

