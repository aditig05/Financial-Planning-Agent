#!/usr/bin/env python3
"""
Demo script for Financial Planning Agent
Shows the agent in action for screencast/demo purposes
"""

from financial_agent import FinancialAgent
import time

def print_separator():
    print("\n" + "="*60 + "\n")

def demo_conversation():
    """Demonstrate a complete conversation with the agent"""
    
    print("🎬 FINANCIAL PLANNING AGENT DEMO")
    print_separator()
    
    # Initialize agent
    agent = FinancialAgent()
    
    # Start conversation
    print("🤖 AGENT:")
    response = agent.start_conversation()
    print(response)
    
    print_separator()
    
    # Simulate user onboarding
    user_responses = [
        ("35", "Age"),
        ("₹75,000", "Annual income"),
        ("50k", "Current savings"),
        ("₹1,000", "Monthly savings"),
        ("65", "Target retirement age"),
        ("80", "Income replacement %"),
        ("6", "Expected return %"),
        ("moderate", "Risk tolerance")
    ]
    
    print("👤 USER ONBOARDING:")
    for user_input, description in user_responses:
        print(f"\n📝 {description}: {user_input}")
        response = agent.process_message(user_input)
        print(f"🤖 AGENT: {response[:100]}...")
        time.sleep(0.5)  # Pause for demo effect
    
    print_separator()
    
    # Show final retirement plan
    print("📊 RETIREMENT PLAN GENERATED!")
    summary = agent.get_summary_card()
    if summary["status"] == "complete":
        print(f"• Retirement Age: {summary['retirement_age']}")
        print(f"• Required Nest Egg: ₹{summary['required_nest_egg']:,.0f}")
        print(f"• Projected Savings: ₹{summary['projected_savings']:,.0f}")
        if summary['surplus_deficit'] >= 0:
            print(f"• Surplus: ₹{summary['surplus_deficit']:,.0f} ✅")
        else:
            print(f"• Shortfall: ₹{abs(summary['surplus_deficit']):,.0f} ⚠️")
    
    print_separator()
    
    # Demonstrate Q&A capabilities
    questions = [
        "When can I retire?",
        "How long will ₹4,00,000 last if I withdraw ₹3,000 per month?",
        "What if inflation is 4%?",
        "How much do I need to save to reach ₹1 crore in 20 years?",
        "What's the rule of 72?",
        "Show me the calculations"
    ]
    
    print("💬 Q&A DEMONSTRATION:")
    for question in questions:
        print(f"\n👤 USER: {question}")
        response = agent.process_message(question)
        # Show first 200 characters of response
        print(f"🤖 AGENT: {response[:200]}...")
        if len(response) > 200:
            print("         [...continued...]")
        time.sleep(1)  # Pause for demo effect
    
    print_separator()
    print("✅ DEMO COMPLETE!")
    print("\n🚀 Key Features Demonstrated:")
    print("• ✅ Persona Building (8 questions)")
    print("• ✅ Retirement Plan Generation")
    print("• ✅ Natural Language Q&A")
    print("• ✅ Financial Calculations")
    print("• ✅ What-If Scenarios")
    print("• ✅ Explain-Your-Work")
    print("\n🎯 Ready for production use!")

def demo_individual_calculations():
    """Demonstrate individual financial calculations"""
    
    print("\n🧮 FINANCIAL CALCULATIONS DEMO")
    print_separator()
    
    from financial_formulas import (
        future_value, present_value, future_value_annuity, 
        rule_of_72, retirement_withdrawal_years
    )
    
    # Future Value example
    fv = future_value(10000, 0.06, 30)
    print(f"💰 Future Value: ₹10,000 at 6% for 30 years = ₹{fv:,.2f}")
    
    # Rule of 72 example
    doubling_time = rule_of_72(6)
    print(f"📈 Rule of 72: Money doubles in {doubling_time:.1f} years at 6%")
    
    # Retirement withdrawal example
    years = retirement_withdrawal_years(400000, 3000, 0.05)
    print(f"⏰ Withdrawal: ₹4,00,000 lasts {years:.1f} years with ₹3,000/month at 5%")
    
    # Annuity example
    fv_annuity = future_value_annuity(1000, 0.06/12, 360)
    print(f"💵 Annuity: ₹1,000/month for 30 years at 6% = ₹{fv_annuity:,.2f}")
    
    print_separator()

if __name__ == "__main__":
    # Run the main demo
    demo_conversation()
    
    # Show individual calculations
    demo_individual_calculations()
    
    print("\n🎉 Thank you for watching the Financial Planning Agent demo!")
    print("📝 Run 'streamlit run app.py' to try the web interface")
    print("🧪 Run 'pytest -v' to see all tests passing") 