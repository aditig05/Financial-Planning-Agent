"""
End-to-end integration tests for the Financial Planning Agent.
Tests complete user scenarios from onboarding to Q&A.
"""

import pytest
from financial_agent import FinancialAgent


class TestEndToEndUserScenario:
    """Test complete user interaction scenarios"""
    
    def test_complete_retirement_planning_scenario(self):
        """
        Test a complete user scenario: onboarding -> planning -> Q&A
        
        Scenario: 35-year-old making $75k, wants to retire at 65 with 80% income replacement
        """
        agent = FinancialAgent()
        
        # Start conversation
        initial_response = agent.start_conversation()
        assert "Welcome" in initial_response
        assert "What's your current age?" in initial_response
        
        # Complete onboarding process
        onboarding_responses = [
            "35",           # age
            "₹75000",       # annual income
            "50000",        # current savings
            "1000",         # monthly savings
            "65",           # target retirement age
            "80",           # income replacement percentage
            "6",            # expected return
            "moderate"      # risk tolerance
        ]
        
        responses = []
        for user_input in onboarding_responses:
            response = agent.process_message(user_input)
            responses.append(response)
        
        # Check that onboarding completed successfully
        assert agent.onboarding_complete
        assert agent.persona.is_complete()
        
        # Verify persona data was captured correctly
        assert agent.persona.age == 35
        assert agent.persona.annual_income == 75000
        assert agent.persona.current_savings == 50000
        assert agent.persona.monthly_savings == 1000
        assert agent.persona.target_retirement_age == 65
        assert agent.persona.income_replacement_percentage == 80
        assert agent.persona.expected_return == 6
        assert agent.persona.risk_tolerance == "moderate"
        
        # Verify initial retirement plan was generated
        final_response = responses[-1]
        assert "Retirement Plan Summary" in final_response
        assert "Required Nest Egg" in final_response
        assert "Projected Savings" in final_response
        
        # Test retirement timing question
        retirement_response = agent.process_message("When can I retire?")
        assert "You can retire at age" in retirement_response
        assert "years from now" in retirement_response
        
        # Test withdrawal longevity question
        withdrawal_response = agent.process_message("How long will my money last if I withdraw ₹3000 per month?")
        assert ("years" in withdrawal_response.lower() or 
                "indefinitely" in withdrawal_response.lower() or
                "sustainable" in withdrawal_response.lower())
        
        # Test savings target question
        savings_response = agent.process_message("How much do I need to save to reach ₹1 crore in 25 years?")
        assert "month" in savings_response
        assert "₹" in savings_response
        
        # Test what-if scenario
        whatif_response = agent.process_message("What if inflation is 4%?")
        assert ("4%" in whatif_response or "impact" in whatif_response.lower())
        
        # Test explain calculations
        explain_response = agent.process_message("Show me the calculations")
        assert ("Formula" in explain_response or 
                "Calculation" in explain_response or
                "Variables" in explain_response)
        
        # Test Rule of 72
        rule_response = agent.process_message("What's the rule of 72?")
        assert "72" in rule_response
        assert "double" in rule_response.lower()
        
        # Test debt vs investment
        debt_response = agent.process_message("Should I pay off my 3% mortgage or invest at 7%?")
        assert ("invest" in debt_response.lower() or 
                "mortgage" in debt_response.lower() or
                "debt" in debt_response.lower())
    
    def test_different_user_profile_scenario(self):
        """
        Test with different user profile: older person, closer to retirement
        """
        agent = FinancialAgent()
        agent.start_conversation()
        
        # 55-year-old with higher income and savings
        onboarding_responses = [
            "55",           # age
            "₹120000",      # annual income  
            "300000",       # current savings
            "2000",         # monthly savings
            "62",           # target retirement age (early retirement)
            "85",           # income replacement percentage
            "5",            # conservative expected return
            "conservative"  # risk tolerance
        ]
        
        for user_input in onboarding_responses:
            response = agent.process_message(user_input)
        
        assert agent.onboarding_complete
        assert agent.persona.age == 55
        assert agent.persona.annual_income == 120000
        
        # Test early retirement scenario
        retirement_response = agent.process_message("Can I retire early?")
        assert "retire" in retirement_response.lower()
        
        # Get summary card to verify calculations
        summary = agent.get_summary_card()
        assert summary["status"] == "complete"
        assert summary["retirement_age"] >= 55  # Should be able to retire
        assert summary["required_nest_egg"] > 0
    
    def test_user_input_variations(self):
        """Test various ways users might input data"""
        agent = FinancialAgent()
        agent.start_conversation()
        
        # Test different input formats
        test_inputs = [
            ("I'm 35 years old", "age"),
            ("My income is ₹75,000 per year", "annual_income"),
            ("I have 50k saved", "current_savings"),
            ("I save about ₹1000 monthly", "monthly_savings"),
            ("I want to retire at 65", "target_retirement_age"),
            ("I need 80% of my income", "income_replacement_percentage"),
            ("I expect 6% returns", "expected_return"),
            ("I'm moderate risk", "risk_tolerance")
        ]
        
        for user_input, field_name in test_inputs:
            agent.current_question_index = 0  # Reset to first question
            agent.onboarding_complete = False
            
            # Find the question for this field
            for i, q in enumerate(agent.onboarding_questions):
                if q["field"] == field_name:
                    agent.current_question_index = i
                    break
            
            response = agent._handle_onboarding(user_input)
            
            # Check that the value was parsed correctly
            parsed_value = getattr(agent.persona, field_name)
            assert parsed_value is not None, f"Failed to parse {field_name} from '{user_input}'"
    
    def test_error_handling_and_recovery(self):
        """Test how the agent handles invalid inputs and recovers"""
        agent = FinancialAgent()
        agent.start_conversation()
        
        # Test invalid age input
        response = agent.process_message("I'm not telling you my age")
        assert "didn't understand" in response.lower() or "what's your current age" in response.lower()
        
        # Test valid age input after invalid
        response = agent.process_message("35")
        assert "got it" in response.lower() or "annual income" in response.lower()
        
        # Test invalid currency input
        response = agent.process_message("I make lots of money")
        assert "didn't understand" in response.lower() or "annual income" in response.lower()
        
        # Test valid currency input
        response = agent.process_message("75000")
        assert "got it" in response.lower() or "saved" in response.lower()
    
    def test_calculator_accuracy_against_known_values(self):
        """Test that our calculations match known financial calculator results"""
        agent = FinancialAgent()
        
        # Set up a standard scenario
        agent.persona.age = 35
        agent.persona.annual_income = 75000
        agent.persona.current_savings = 50000
        agent.persona.monthly_savings = 1000
        agent.persona.target_retirement_age = 65
        agent.persona.income_replacement_percentage = 80
        agent.persona.expected_return = 6
        agent.onboarding_complete = True
        
        # Test retirement age calculation
        summary = agent.get_summary_card()
        
        # With $1000/month for 30 years at 6%, plus $50k starting amount
        # Should accumulate to around $1.2M+
        # For 80% of $75k income ($60k/year), need $1.5M at 4% withdrawal rate
        
        assert summary["projected_savings"] > 1200000  # Should have at least $1.2M
        assert summary["required_nest_egg"] == 1500000  # 60k / 0.04 = 1.5M
        assert 60 <= summary["retirement_age"] <= 70  # Should retire between 60-70
        
        # Test specific withdrawal scenario (use function directly to control inputs)
        from financial_formulas import retirement_withdrawal_years
        years = retirement_withdrawal_years(400000, 3000, 0.06)
        # At 6% return, should last about 18 years  
        assert 18 <= years <= 19
        
        # Test savings target
        response = agent.process_message("How much do I need to save monthly to reach ₹1 crore in 25 years?")
        # Should provide a meaningful response with a dollar amount
        assert "₹" in response and "month" in response
    
    def test_conversation_memory_and_context(self):
        """Test that the agent maintains context throughout conversation"""
        agent = FinancialAgent()
        
        # Complete onboarding
        agent.start_conversation()
        onboarding_responses = ["35", "75000", "50000", "1000", "65", "80", "6", "moderate"]
        for response in onboarding_responses:
            agent.process_message(response)
        
        # Ask a question that requires calculation
        agent.process_message("When can I retire?")
        
        # Ask for explanation - should refer to the previous calculation
        explain_response = agent.process_message("Explain that calculation")
        assert ("formula" in explain_response.lower() or 
                "calculation" in explain_response.lower() or
                "variables" in explain_response.lower())
        
        # Ask a follow-up question
        followup_response = agent.process_message("What if I save ₹1500 per month instead?")
        # Should handle the new scenario
        assert ("1500" in followup_response or 
                "increasing" in followup_response.lower() or
                "earlier" in followup_response.lower())


if __name__ == "__main__":
    pytest.main([__file__, "-v"]) 