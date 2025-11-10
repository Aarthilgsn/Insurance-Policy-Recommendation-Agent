import streamlit as st
import json
from groq import Groq

# Initialize Groq client
client = Groq(api_key="API_KEY_HERE")

st.title("Insurance Advisor Chat & Recommendation")
st.write("Choose a mode to either get a personalized plan or ask anything about insurance.")

# Load policies once
with open("policies.json", "r") as f:
    policies = json.load(f)

# Initialize session states
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "system", "content": "You are an expert insurance advisor. Provide clear, detailed, and user-friendly advice."}
    ]
if "last_recommendation" not in st.session_state:
    st.session_state.last_recommendation = ""
if "current_mode" not in st.session_state:
    st.session_state.current_mode = "Personalized Recommendation"

# Mode selection
mode = st.radio("Choose Mode:", ["Personalized Recommendation", "Ask Anything (Chat)"])

# Reset content when switching modes
if mode != st.session_state.current_mode:
    if mode == "Personalized Recommendation":
        st.session_state.chat_messages = [
            {"role": "system", "content": "You are an expert insurance advisor. Provide clear, detailed, and user-friendly advice."}
        ]
    else:  # Chat mode
        st.session_state.last_recommendation = ""
    st.session_state.current_mode = mode

# ---------------- PERSONALIZED RECOMMENDATION MODE ----------------
if mode == "Personalized Recommendation":
    st.subheader("Enter your details for a personalized insurance plan")
    age = st.number_input("Enter your Age", min_value=1, max_value=100, value=25)
    family_size = st.number_input("Family Members to cover", min_value=1, max_value=10, value=1)
    health_condition = st.selectbox("Health Condition", ["None", "Diabetes", "BP", "Heart Issue", "Other"])
    income = st.number_input("Annual Income", min_value=10000, value=300000)

    if st.button("Get Best Plan"):
        # Prompt for AI
        prompt = f"""
        User details:
        Age: {age}
        Family Members: {family_size}
        Health Condition: {health_condition}
        Annual Income: {income}

        Available insurance plans:
        {json.dumps(policies)}

        Based on user's details, recommend the most suitable plan.
        Explain why the plan is best and provide estimated monthly premium.
        """
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are an expert insurance advisor."},
                {"role": "user", "content": prompt}
            ]
        )
        st.session_state.last_recommendation = response.choices[0].message.content

    # Show only the personalized recommendation
    if st.session_state.last_recommendation:
        st.subheader("Recommended Plan")
        st.write(st.session_state.last_recommendation)

# ---------------- CHAT MODE ----------------
elif mode == "Ask Anything (Chat)":
    user_input = st.text_input("You:", placeholder="Ask anything about insurance...")
    if user_input:
        st.session_state.chat_messages.append({"role": "user", "content": user_input})
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=st.session_state.chat_messages
        )
        answer = response.choices[0].message.content
        st.session_state.chat_messages.append({"role": "assistant", "content": answer})

    # Show only chat history
    st.subheader("Chat History")
    for msg in st.session_state.chat_messages[1:]:  # Skip system message
        if msg["role"] == "user":
            st.markdown(f"**You:** {msg['content']}")
        else:
            st.markdown(f"**Advisor:** {msg['content']}")




## To run the app, use the command:
## python -m streamlit run app.py
