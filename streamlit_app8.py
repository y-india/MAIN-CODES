#st.checkbox



import streamlit as st

st.header('st.checkbox')

st.write('What would you like to order?')

pizza = st.checkbox('Pizza')
burger = st.checkbox('Burger')
sandwich = st.checkbox('Sandwich')
salad = st.checkbox('Salad')

if pizza:
    st.write('You ordered a pizza.')
    st.selectbox(
        'Choose your pizza size:',
        ('Small', 'Medium', 'Large', 'Extra Large')
    )
    if st.button('Submit Pizza Order'):
        st.write('Thank you for your order!')



if burger:
    st.write('You ordered a burger.')
    st.selectbox(
        'Choose your burger type:',
        ('Beef', 'Chicken', 'Veggie', 'Fish')
    )
    if st.button('Submit Burger Order'):
        st.write('Thank you for your order!')



if sandwich:
    st.write('You ordered a sandwich.')
    st.selectbox(
        'Choose your sandwich bread:',
        ('White', 'Whole Wheat', 'Multigrain', 'Sourdough')
    )
    if st.button('Submit Sandwich Order'):
        st.write('Thank you for your order!')



if salad:
    st.write('You ordered a salad.')
    st.selectbox(
        'Choose your salad dressing:',
        ('Ranch', 'Italian', 'Caesar', 'Vinaigrette')
    )
    if st.button('Submit Salad Order'):
        st.write('Thank you for your order!')

if not (pizza or burger or sandwich or salad):
    st.write('Please select at least one item to order.')


