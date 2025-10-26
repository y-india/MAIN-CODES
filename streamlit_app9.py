#st.latex

#A simple app that displays 
#a mathematical equation using LaTeX syntax via the st.latex command.


import streamlit as st

st.title("📐 Class 10 Trigonometry Formulas")

# 1. Basic Trigonometric Ratios
st.header("1️⃣ Basic Trigonometric Ratios")
st.latex(r"""
\sin \theta = \frac{\text{Perpendicular}}{\text{Hypotenuse}}, \quad
\cos \theta = \frac{\text{Base}}{\text{Hypotenuse}}, \quad
\tan \theta = \frac{\text{Perpendicular}}{\text{Base}}
""")
st.latex(r"""
\csc \theta = \frac{1}{\sin \theta}, \quad
\sec \theta = \frac{1}{\cos \theta}, \quad
\cot \theta = \frac{1}{\tan \theta}
""")

# 2. Reciprocal Identities
st.header("2️⃣ Reciprocal Identities")
st.latex(r"""
\sin \theta = \frac{1}{\csc \theta}, \quad
\cos \theta = \frac{1}{\sec \theta}, \quad
\tan \theta = \frac{1}{\cot \theta}, \quad
\cot \theta = \frac{1}{\tan \theta}
""")

# 3. Quotient Identities
st.header("3️⃣ Quotient Identities")
st.latex(r"""
\tan \theta = \frac{\sin \theta}{\cos \theta}, \quad
\cot \theta = \frac{\cos \theta}{\sin \theta}
""")

# 4. Pythagorean Identities
st.header("4️⃣ Pythagorean Identities")
st.latex(r"""
\sin^2 \theta + \cos^2 \theta = 1
""")
st.latex(r"""
1 + \tan^2 \theta = \sec^2 \theta
""")
st.latex(r"""
1 + \cot^2 \theta = \csc^2 \theta
""")

# 5. Trigonometric Ratios of Special Angles
st.header("5️⃣ Trigonometric Ratios of Special Angles")
st.latex(r"""
\begin{array}{|c|c|c|c|c|c|}
\hline
\theta & 0^\circ & 30^\circ & 45^\circ & 60^\circ & 90^\circ \\
\hline
\sin \theta & 0 & \frac{1}{2} & \frac{1}{\sqrt{2}} & \frac{\sqrt{3}}{2} & 1 \\
\hline
\cos \theta & 1 & \frac{\sqrt{3}}{2} & \frac{1}{\sqrt{2}} & \frac{1}{2} & 0 \\
\hline
\tan \theta & 0 & \frac{1}{\sqrt{3}} & 1 & \sqrt{3} & \text{Not defined} \\
\hline
\end{array}
""")

# 6. Complementary Angles
st.header("6️⃣ Complementary Angle Identities")
st.latex(r"""
\sin(90^\circ - \theta) = \cos \theta, \quad
\cos(90^\circ - \theta) = \sin \theta
""")
st.latex(r"""
\tan(90^\circ - \theta) = \cot \theta, \quad
\cot(90^\circ - \theta) = \tan \theta
""")
st.latex(r"""
\sec(90^\circ - \theta) = \csc \theta, \quad
\csc(90^\circ - \theta) = \sec \theta
""")

# 7. Summary
st.header("7️⃣ Summary of Important Identities")
st.latex(r"""
\tan \theta = \frac{\sin \theta}{\cos \theta}, \quad
\cot \theta = \frac{\cos \theta}{\sin \theta}
""")
st.latex(r"""
\sin^2 \theta + \cos^2 \theta = 1, \quad
1 + \tan^2 \theta = \sec^2 \theta, \quad
1 + \cot^2 \theta = \csc^2 \theta
""")






st.markdown("© 2024 MathFormulas Inc.")