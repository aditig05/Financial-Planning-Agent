"""
Streamlit web application for the Financial Planning Agent.
Provides a chat interface and summary dashboard.
"""

import streamlit as st
import json
from financial_agent import FinancialAgent
from datetime import datetime


def init_session_state():
    """Initialize session state variables"""
    if 'agent' not in st.session_state:
        st.session_state.agent = FinancialAgent()
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'conversation_started' not in st.session_state:
        st.session_state.conversation_started = False


def display_summary_card():
    """Display the financial summary card"""
    summary = st.session_state.agent.get_summary_card()
    
    if summary["status"] == "incomplete":
        st.sidebar.markdown("### 📋 Financial Profile")
        st.sidebar.info("Complete the questionnaire to see your retirement summary!")
        return
    
    st.sidebar.markdown("### 📊 Your Retirement Plan")
    
    # Key metrics
    col1, col2 = st.sidebar.columns(2)
    with col1:
        st.metric("Retirement Age", f"{summary['retirement_age']}")
        st.metric("Years to Go", f"{summary['years_to_retirement']}")
    
    with col2:
        st.metric("Required Nest Egg", f"₹{summary['required_nest_egg']:,.0f}")
        st.metric("Projected Savings", f"₹{summary['projected_savings']:,.0f}")
    
    # Progress bar
    progress = min(summary['projected_savings'] / summary['required_nest_egg'], 1.0)
    st.sidebar.progress(progress)
    
    # Status indicator
    if summary['surplus_deficit'] >= 0:
        st.sidebar.success(f"✅ On track! Surplus: ₹{summary['surplus_deficit']:,.0f}")
    else:
        monthly_shortfall = abs(summary['surplus_deficit']) / (summary['years_to_retirement'] * 12)
        st.sidebar.warning(f"⚠️ Shortfall: ₹{abs(summary['surplus_deficit']):,.0f}")
        st.sidebar.info(f"💡 Increase monthly savings by ₹{monthly_shortfall:,.0f}")
    
    # Quick stats
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Current Settings:**")
    st.sidebar.write(f"• Age: {summary['current_age']}")
    st.sidebar.write(f"• Monthly Savings: ₹{summary['monthly_savings']:,.0f}")
    st.sidebar.write(f"• Expected Return: {summary['expected_return']}%")


def display_chat_message(message, is_user=False):
    """Display a chat message"""
    if is_user:
        with st.chat_message("user"):
            st.write(message)
    else:
        with st.chat_message("assistant"):
            st.markdown(message)


def main():
    """Main application"""
    st.set_page_config(
        page_title="Financial Planning Agent",
        page_icon="💰",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    init_session_state()
    
    # Header
    st.title("💰 Financial Planning Agent")
    st.markdown("*Your personal AI retirement advisor*")
    
    # Sidebar with summary
    display_summary_card()
    
    # Main chat interface
    chat_container = st.container()
    
    with chat_container:
        # Display conversation history
        for message in st.session_state.messages:
            display_chat_message(message["content"], message["is_user"])
        
        # Start conversation if not started
        if not st.session_state.conversation_started:
            initial_message = st.session_state.agent.start_conversation()
            st.session_state.messages.append({
                "content": initial_message,
                "is_user": False,
                "timestamp": datetime.now()
            })
            st.session_state.conversation_started = True
            display_chat_message(initial_message, False)
        
        # Chat input
        if prompt := st.chat_input("Type your message here..."):
            # Add user message
            st.session_state.messages.append({
                "content": prompt,
                "is_user": True,
                "timestamp": datetime.now()
            })
            display_chat_message(prompt, True)
            
            # Get agent response
            with st.spinner("Thinking..."):
                response = st.session_state.agent.process_message(prompt)
            
            # Add agent response
            st.session_state.messages.append({
                "content": response,
                "is_user": False,
                "timestamp": datetime.now()
            })
            display_chat_message(response, False)
            
            # Refresh the page to update sidebar
            st.rerun()
    
    # Footer with example questions
    if st.session_state.agent.onboarding_complete:
        st.markdown("---")
        st.markdown("### 💡 Try asking me:")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("When can I retire?"):
                st.session_state.messages.append({
                    "content": "When can I retire?",
                    "is_user": True,
                    "timestamp": datetime.now()
                })
                response = st.session_state.agent.process_message("When can I retire?")
                st.session_state.messages.append({
                    "content": response,
                    "is_user": False,
                    "timestamp": datetime.now()
                })
                st.rerun()
        
        with col2:
            if st.button("Show me the calculations"):
                st.session_state.messages.append({
                    "content": "Show me the calculations",
                    "is_user": True,
                    "timestamp": datetime.now()
                })
                response = st.session_state.agent.process_message("Show me the calculations")
                st.session_state.messages.append({
                    "content": response,
                    "is_user": False,
                    "timestamp": datetime.now()
                })
                st.rerun()
        
        with col3:
            if st.button("What if inflation is 4%?"):
                st.session_state.messages.append({
                    "content": "What if inflation is 4%?",
                    "is_user": True,
                    "timestamp": datetime.now()
                })
                response = st.session_state.agent.process_message("What if inflation is 4%?")
                st.session_state.messages.append({
                    "content": response,
                    "is_user": False,
                    "timestamp": datetime.now()
                })
                st.rerun()
    
    # Debug info (can be removed in production)
    if st.sidebar.checkbox("Show Debug Info"):
        st.sidebar.markdown("### 🐛 Debug Info")
        st.sidebar.write(f"Onboarding complete: {st.session_state.agent.onboarding_complete}")
        st.sidebar.write(f"Current question: {st.session_state.agent.current_question_index}")
        st.sidebar.write(f"Messages count: {len(st.session_state.messages)}")
        
        if st.sidebar.button("Reset Conversation"):
            st.session_state.clear()
            st.rerun()


if __name__ == "__main__":
    main() 