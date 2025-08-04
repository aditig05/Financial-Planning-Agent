"""
Financial Planning Agent - Main conversational agent for retirement planning.
Handles persona building, natural language Q&A, and financial calculations.
"""

import re
import json
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from financial_formulas import (
    future_value, present_value, future_value_annuity, present_value_annuity,
    nper, rule_of_72, payment_for_future_value, retirement_withdrawal_years,
    retirement_age_calculator
)


@dataclass
class UserPersona:
    """User financial profile and goals"""
    age: Optional[int] = None
    annual_income: Optional[float] = None
    current_savings: Optional[float] = None
    monthly_savings: Optional[float] = None
    target_retirement_age: Optional[int] = None
    income_replacement_percentage: Optional[float] = None
    expected_return: Optional[float] = None
    risk_tolerance: Optional[str] = None
    has_debt: Optional[bool] = None
    debt_amount: Optional[float] = None
    
    def is_complete(self) -> bool:
        """Check if we have enough information for basic calculations"""
        required_fields = [
            self.age, self.annual_income, self.current_savings, 
            self.monthly_savings, self.expected_return
        ]
        return all(field is not None for field in required_fields)
    
    def missing_fields(self) -> List[str]:
        """Return list of missing required fields"""
        missing = []
        if self.age is None:
            missing.append("age")
        if self.annual_income is None:
            missing.append("annual income")
        if self.current_savings is None:
            missing.append("current savings")
        if self.monthly_savings is None:
            missing.append("monthly savings amount")
        if self.expected_return is None:
            missing.append("expected investment return")
        return missing


class FinancialAgent:
    """Main financial planning agent"""
    
    def __init__(self):
        self.persona = UserPersona()
        self.conversation_history = []
        self.onboarding_complete = False
        self.last_calculation = None
        self.last_explanation = None
        
        # Define onboarding questions
        self.onboarding_questions = [
            {
                "field": "age",
                "question": "What's your current age?",
                "type": "int",
                "validator": lambda x: 18 <= x <= 100
            },
            {
                "field": "annual_income",
                "question": "What's your current annual income (before taxes)?",
                "type": "currency",
                "validator": lambda x: x > 0
            },
            {
                "field": "current_savings",
                "question": "How much do you currently have saved for retirement?",
                "type": "currency",
                "validator": lambda x: x >= 0
            },
            {
                "field": "monthly_savings",
                "question": "How much do you save for retirement each month?",
                "type": "currency",
                "validator": lambda x: x >= 0
            },
            {
                "field": "target_retirement_age",
                "question": "At what age would you like to retire?",
                "type": "int",
                "validator": lambda x: x > self.persona.age if self.persona.age else True
            },
            {
                "field": "income_replacement_percentage",
                "question": "What percentage of your current income would you like in retirement? (e.g., 80 for 80%)",
                "type": "percentage",
                "validator": lambda x: 0 < x <= 150
            },
            {
                "field": "expected_return",
                "question": "What annual investment return do you expect? (e.g., 6 for 6%)",
                "type": "percentage",
                "validator": lambda x: 0 <= x <= 20
            },
            {
                "field": "risk_tolerance",
                "question": "How would you describe your investment risk tolerance? (conservative, moderate, aggressive)",
                "type": "text",
                "validator": lambda x: x.lower() in ["conservative", "moderate", "aggressive"]
            }
        ]
        self.current_question_index = 0
    
    def start_conversation(self) -> str:
        """Start the initial conversation"""
        response = """👋 Welcome! I'm your Financial Planning Agent.

I'll help you create a personalized retirement plan by asking a few questions about your financial situation, then provide calculations and answer any questions you have.

Let's start building your financial profile!

"""
        if self.current_question_index < len(self.onboarding_questions):
            response += self.onboarding_questions[self.current_question_index]["question"]
        
        return response
    
    def process_message(self, message: str) -> str:
        """Process user message and return appropriate response"""
        self.conversation_history.append({"user": message, "timestamp": "now"})
        
        if not self.onboarding_complete:
            return self._handle_onboarding(message)
        else:
            return self._handle_question(message)
    
    def _handle_onboarding(self, message: str) -> str:
        """Handle onboarding process"""
        if self.current_question_index >= len(self.onboarding_questions):
            self.onboarding_complete = True
            return self._generate_initial_plan()
        
        current_q = self.onboarding_questions[self.current_question_index]
        parsed_value = self._parse_user_input(message, current_q["type"])
        
        if parsed_value is None:
            return f"I didn't understand that. {current_q['question']}"
        
        if not current_q["validator"](parsed_value):
            return f"That doesn't seem right. {current_q['question']}"
        
        # Store the value
        setattr(self.persona, current_q["field"], parsed_value)
        
        # Move to next question
        self.current_question_index += 1
        
        if self.current_question_index < len(self.onboarding_questions):
            next_q = self.onboarding_questions[self.current_question_index]
            return f"Got it! {next_q['question']}"
        else:
            self.onboarding_complete = True
            return self._generate_initial_plan()
    
    def _parse_user_input(self, message: str, input_type: str) -> Any:
        """Parse user input based on expected type"""
        message = message.strip().lower()
        
        try:
            if input_type == "int":
                # Extract number from message
                numbers = re.findall(r'\d+', message)
                return int(numbers[0]) if numbers else None
            
            elif input_type == "currency":
                # Handle currency formats: ₹50000, 50k, 50000, etc.
                message = message.replace('₹', '').replace('Rs', '').replace('rs', '').replace(',', '')
                
                # Handle 'k' notation (e.g., 50k = 50000)
                if 'k' in message:
                    numbers = re.findall(r'[\d.]+', message)
                    if numbers:
                        return float(numbers[0]) * 1000
                
                # Handle 'l' notation (e.g., 5l = 500000)
                if 'l' in message:
                    numbers = re.findall(r'[\d.]+', message)
                    if numbers:
                        return float(numbers[0]) * 100000
                
                # Handle 'cr' notation (e.g., 1cr = 10000000)
                if 'cr' in message:
                    numbers = re.findall(r'[\d.]+', message)
                    if numbers:
                        return float(numbers[0]) * 10000000
                
                # Handle 'm' notation (e.g., 1.5m = 1500000)
                if 'm' in message:
                    numbers = re.findall(r'[\d.]+', message)
                    if numbers:
                        return float(numbers[0]) * 1000000
                
                # Handle regular numbers
                numbers = re.findall(r'[\d.]+', message)
                return float(numbers[0]) if numbers else None
            
            elif input_type == "percentage":
                # Extract percentage or decimal
                numbers = re.findall(r'[\d.]+', message)
                if numbers:
                    value = float(numbers[0])
                    # If it looks like a percentage (>2), keep as is
                    # If it looks like a decimal (<2), convert to percentage
                    return value if value > 2 else value * 100
                return None
            
            elif input_type == "text":
                # Handle text inputs with some preprocessing
                if "conservative" in message:
                    return "conservative"
                elif "moderate" in message:
                    return "moderate"
                elif "aggressive" in message:
                    return "aggressive"
                return message
            
        except (ValueError, IndexError):
            return None
        
        return None
    
    def _generate_initial_plan(self) -> str:
        """Generate initial retirement plan summary"""
        if not self.persona.is_complete():
            missing = self.persona.missing_fields()
            return f"I need a bit more information: {', '.join(missing)}"
        
        # Calculate retirement projections
        retirement_age, required_nest_egg = retirement_age_calculator(
            self.persona.age,
            self.persona.monthly_savings,
            self.persona.current_savings,
            self.persona.income_replacement_percentage / 100,
            self.persona.annual_income,
            self.persona.expected_return / 100
        )
        
        target_annual_income = self.persona.annual_income * (self.persona.income_replacement_percentage / 100)
        years_to_retirement = retirement_age - self.persona.age
        
        # Calculate what they'll have if they continue current savings
        monthly_rate = (self.persona.expected_return / 100) / 12
        total_months = years_to_retirement * 12
        
        fv_current = future_value(self.persona.current_savings, self.persona.expected_return / 100, years_to_retirement)
        fv_savings = future_value_annuity(self.persona.monthly_savings, monthly_rate, total_months)
        projected_total = fv_current + fv_savings
        
        surplus_deficit = projected_total - required_nest_egg
        
        response = f"""
🎯 **Your Retirement Plan Summary**

**Personal Profile:**
• Age: {self.persona.age}
• Current Income: ₹{self.persona.annual_income:,.0f}/year
• Current Savings: ₹{self.persona.current_savings:,.0f}
• Monthly Savings: ₹{self.persona.monthly_savings:,.0f}
• Target Retirement: Age {retirement_age}

**Projections:**
• Required Nest Egg: ₹{required_nest_egg:,.0f}
• Projected Savings by Age {retirement_age}: ₹{projected_total:,.0f}
• Annual Surplus/Deficit: ₹{surplus_deficit:,.0f}

**Key Insights:**
"""
        
        if surplus_deficit >= 0:
            response += f"✅ Great news! You're on track to meet your retirement goals with ₹{surplus_deficit:,.0f} to spare."
        else:
            monthly_shortfall = abs(surplus_deficit) / total_months
            response += f"⚠️ You have a shortfall of ₹{abs(surplus_deficit):,.0f}. Consider increasing monthly savings by ₹{monthly_shortfall:,.0f}."
        
        response += "\n\n💬 **Ask me anything!** Try questions like:\n"
        response += "• 'When can I retire?'\n"
        response += "• 'How long will my money last if I withdraw ₹3000/month?'\n"
        response += "• 'What if inflation is 4%?'\n"
        response += "• 'Show me the calculations'\n"
        
        return response
    
    def _handle_question(self, message: str) -> str:
        """Handle post-onboarding questions"""
        message_lower = message.lower()
        
        # Question classification
        if any(phrase in message_lower for phrase in ['when can i retire', 'retirement age', 'when to retire']):
            return self._answer_retirement_timing()
        
        elif any(phrase in message_lower for phrase in ['how long will', 'money last', 'withdraw']):
            return self._answer_money_longevity(message)
        
        elif any(phrase in message_lower for phrase in ['how much', 'save', 'need to save']) and 'what if' not in message_lower:
            return self._answer_savings_target(message)
        
        elif any(phrase in message_lower for phrase in ['what if']) and any(phrase in message_lower for phrase in ['save', 'saving']):
            return self._answer_what_if_savings(message)
        
        elif any(phrase in message_lower for phrase in ['what if', 'inflation', 'return']):
            return self._answer_what_if(message)
        
        elif any(phrase in message_lower for phrase in ['explain', 'calculation', 'formula', 'show work']):
            return self._explain_calculations()
        
        elif any(phrase in message_lower for phrase in ['rule of 72', 'doubling', 'double']):
            return self._answer_rule_of_72()
        
        elif any(phrase in message_lower for phrase in ['mortgage', 'debt', 'pay off']):
            return self._answer_debt_vs_invest(message)
        
        else:
            return self._provide_general_help()
    
    def _answer_retirement_timing(self) -> str:
        """Answer when user can retire"""
        retirement_age, required_nest_egg = retirement_age_calculator(
            self.persona.age,
            self.persona.monthly_savings,
            self.persona.current_savings,
            self.persona.income_replacement_percentage / 100,
            self.persona.annual_income,
            self.persona.expected_return / 100
        )
        
        years_to_retirement = retirement_age - self.persona.age
        
        self.last_calculation = {
            "type": "retirement_age",
            "inputs": {
                "current_age": self.persona.age,
                "monthly_savings": self.persona.monthly_savings,
                "current_savings": self.persona.current_savings,
                "annual_return": self.persona.expected_return / 100
            },
            "result": retirement_age,
            "explanation": f"Based on your current savings rate of ${self.persona.monthly_savings:,.0f}/month and {self.persona.expected_return}% expected return, you can retire at age {retirement_age}."
        }
        
        return f"📅 **You can retire at age {retirement_age}** ({years_to_retirement} years from now)\n\n" \
               f"You'll need ₹{required_nest_egg:,.0f} to maintain {self.persona.income_replacement_percentage}% of your current income.\n\n" \
               f"💡 *This assumes you continue saving ₹{self.persona.monthly_savings:,.0f}/month at {self.persona.expected_return}% annual return.*"
    
    def _answer_money_longevity(self, message: str) -> str:
        """Answer how long money will last with withdrawals"""
        # Extract withdrawal amount from message - look for the withdrawal amount specifically
        withdrawal_match = re.search(r'withdraw\s*\$?(\d+(?:,\d{3})*)', message.lower())
        if not withdrawal_match:
            # Try alternative patterns
            withdrawal_match = re.search(r'\$(\d+(?:,\d{3})*)\s*(?:per\s*month|month|/month)', message.lower())
        if not withdrawal_match:
            return "How much would you like to withdraw per month? Please specify an amount."
        
        withdrawal_amount = float(withdrawal_match.group(1).replace(',', ''))
        
        # Use current projected retirement balance or ask for balance
        retirement_age, required_nest_egg = retirement_age_calculator(
            self.persona.age,
            self.persona.monthly_savings,
            self.persona.current_savings,
            self.persona.income_replacement_percentage / 100,
            self.persona.annual_income,
            self.persona.expected_return / 100
        )
        
        years_to_retirement = retirement_age - self.persona.age
        monthly_rate = (self.persona.expected_return / 100) / 12
        total_months = years_to_retirement * 12
        
        fv_current = future_value(self.persona.current_savings, self.persona.expected_return / 100, years_to_retirement)
        fv_savings = future_value_annuity(self.persona.monthly_savings, monthly_rate, total_months)
        projected_balance = fv_current + fv_savings
        
        years_lasting = retirement_withdrawal_years(projected_balance, withdrawal_amount, self.persona.expected_return / 100)
        
        self.last_calculation = {
            "type": "withdrawal_longevity",
            "inputs": {
                "balance": projected_balance,
                "monthly_withdrawal": withdrawal_amount,
                "annual_rate": self.persona.expected_return / 100
            },
            "result": years_lasting,
            "explanation": f"With ${projected_balance:,.0f} and withdrawing ${withdrawal_amount:,.0f}/month at {self.persona.expected_return}% return"
        }
        
        if years_lasting == float('inf'):
            return f"💰 **Great news!** Withdrawing ${withdrawal_amount:,.0f}/month from your projected balance of ${projected_balance:,.0f} is sustainable indefinitely!\n\n" \
                   f"💡 *Your withdrawal rate ({withdrawal_amount * 12 / projected_balance * 100:.1f}%) is less than your expected return ({self.persona.expected_return}%).*"
        else:
            return f"⏰ **Your money will last {years_lasting:.1f} years** withdrawing ${withdrawal_amount:,.0f}/month\n\n" \
                   f"From your projected retirement balance of ${projected_balance:,.0f} at {self.persona.expected_return}% annual return.\n\n" \
                   f"💡 *Consider reducing withdrawals or increasing savings to extend longevity.*"
    
    def _answer_savings_target(self, message: str) -> str:
        """Answer how much to save for a target"""
        # Extract target amount
        target_match = re.search(r'\$?(\d+(?:,\d{3})*(?:\.\d{2})?)', message)
        if not target_match:
            return "What's your target savings amount? Please specify a dollar amount."
        
        target_amount = float(target_match.group(1).replace(',', ''))
        
        # Extract timeframe (default to retirement age)
        years_match = re.search(r'(\d+)\s*years?', message)
        if years_match:
            years = int(years_match.group(1))
        else:
            retirement_age = self.persona.target_retirement_age or 65
            years = retirement_age - self.persona.age
        
        monthly_rate = (self.persona.expected_return / 100) / 12
        months = years * 12
        
        required_monthly_payment = payment_for_future_value(target_amount, monthly_rate, months)
        
        self.last_calculation = {
            "type": "savings_target",
            "inputs": {
                "target_amount": target_amount,
                "annual_rate": self.persona.expected_return / 100,
                "years": years
            },
            "result": required_monthly_payment,
            "explanation": f"To reach ₹{target_amount:,.0f} in {years} years at {self.persona.expected_return}% return"
        }
        
        return f"💰 **To reach ₹{target_amount:,.0f} in {years} years**, you need to save **₹{required_monthly_payment:,.0f}/month**\n\n" \
               f"This assumes {self.persona.expected_return}% annual return.\n\n" \
               f"📊 Your current savings: ₹{self.persona.monthly_savings:,.0f}/month " \
               f"({'✅ Sufficient!' if self.persona.monthly_savings >= required_monthly_payment else f'❌ Increase by ₹{required_monthly_payment - self.persona.monthly_savings:,.0f}'})"
    
    def _answer_what_if(self, message: str) -> str:
        """Handle what-if scenarios"""
        # Extract new rate from message
        rate_match = re.search(r'(\d+(?:\.\d+)?)\s*%?', message)
        if not rate_match:
            return "What rate would you like me to analyze? Please specify a percentage."
        
        new_rate = float(rate_match.group(1))
        if new_rate > 1:  # Assume it's a percentage
            new_rate = new_rate / 100
        
        # Recalculate with new rate
        original_rate = self.persona.expected_return / 100
        
        # Calculate retirement age with new rate
        retirement_age_new, nest_egg_new = retirement_age_calculator(
            self.persona.age,
            self.persona.monthly_savings,
            self.persona.current_savings,
            self.persona.income_replacement_percentage / 100,
            self.persona.annual_income,
            new_rate
        )
        
        retirement_age_original, nest_egg_original = retirement_age_calculator(
            self.persona.age,
            self.persona.monthly_savings,
            self.persona.current_savings,
            self.persona.income_replacement_percentage / 100,
            self.persona.annual_income,
            original_rate
        )
        
        age_difference = retirement_age_new - retirement_age_original
        
        self.last_calculation = {
            "type": "what_if_analysis",
            "inputs": {
                "original_rate": original_rate,
                "new_rate": new_rate
            },
            "result": {
                "age_difference": age_difference,
                "new_retirement_age": retirement_age_new
            },
            "explanation": f"Comparing {original_rate*100}% vs {new_rate*100}% return scenarios"
        }
        
        scenario_type = "inflation" if "inflation" in message.lower() else "return"
        
        if age_difference > 0:
            return f"📉 **Impact of {new_rate*100}% {scenario_type}:**\n\n" \
                   f"• Retirement age would increase to **{retirement_age_new}** ({age_difference:+.1f} years)\n" \
                   f"• Required nest egg: ₹{nest_egg_new:,.0f}\n\n" \
                   f"💡 *Lower returns mean you'll need to save longer or increase monthly contributions.*"
        elif age_difference < 0:
            return f"📈 **Impact of {new_rate*100}% {scenario_type}:**\n\n" \
                   f"• Retirement age would improve to **{retirement_age_new}** ({age_difference:+.1f} years)\n" \
                   f"• Required nest egg: ₹{nest_egg_new:,.0f}\n\n" \
                   f"✅ *Higher returns allow earlier retirement with the same savings rate!*"
        else:
            return f"📊 **No significant change** with {new_rate*100}% {scenario_type} rate."
    
    def _answer_what_if_savings(self, message: str) -> str:
        """Handle what-if scenarios for savings changes"""
        # Extract new savings amount
        savings_match = re.search(r'₹?(\d+(?:,\d{3})*)', message)
        if not savings_match:
            return "What savings amount would you like me to analyze?"
        
        new_savings = float(savings_match.group(1).replace(',', ''))
        
        # Calculate with new savings amount
        retirement_age_new, nest_egg_new = retirement_age_calculator(
            self.persona.age,
            new_savings,
            self.persona.current_savings,
            self.persona.income_replacement_percentage / 100,
            self.persona.annual_income,
            self.persona.expected_return / 100
        )
        
        retirement_age_original, nest_egg_original = retirement_age_calculator(
            self.persona.age,
            self.persona.monthly_savings,
            self.persona.current_savings,
            self.persona.income_replacement_percentage / 100,
            self.persona.annual_income,
            self.persona.expected_return / 100
        )
        
        age_difference = retirement_age_new - retirement_age_original
        
        self.last_calculation = {
            "type": "what_if_savings",
            "inputs": {
                "original_savings": self.persona.monthly_savings,
                "new_savings": new_savings
            },
            "result": {
                "age_difference": age_difference,
                "new_retirement_age": retirement_age_new
            },
            "explanation": f"Comparing ${self.persona.monthly_savings:,.0f}/month vs ${new_savings:,.0f}/month savings"
        }
        
        if age_difference < 0:
            return f"💰 **Great news!** Increasing to ₹{new_savings:,.0f}/month would allow you to retire at age **{retirement_age_new}** ({abs(age_difference):+.1f} years earlier)\n\n" \
                   f"💡 *Higher savings rate accelerates your retirement timeline!*"
        elif age_difference > 0:
            return f"📉 **Impact of ₹{new_savings:,.0f}/month:**\n\n" \
                   f"• Retirement age would increase to **{retirement_age_new}** ({age_difference:+.1f} years later)\n\n" \
                   f"💡 *Lower savings rate delays retirement. Consider maintaining higher contributions.*"
        else:
            return f"📊 **Similar timeline** with ₹{new_savings:,.0f}/month savings rate."
    
    def _answer_rule_of_72(self) -> str:
        """Explain rule of 72"""
        doubling_time = rule_of_72(self.persona.expected_return)
        
        self.last_calculation = {
            "type": "rule_of_72",
            "inputs": {
                "rate_percent": self.persona.expected_return
            },
            "result": doubling_time,
            "explanation": f"Rule of 72: 72 ÷ {self.persona.expected_return}% = {doubling_time} years"
        }
        
        return f"🔢 **Rule of 72:** Your money will double in approximately **{doubling_time:.1f} years** at {self.persona.expected_return}%\n\n" \
               f"💡 *This means ₹{self.persona.current_savings:,.0f} today becomes ₹{self.persona.current_savings * 2:,.0f} in {doubling_time:.1f} years!*"
    
    def _answer_debt_vs_invest(self, message: str) -> str:
        """Answer debt vs investment questions"""
        # Extract debt rate if mentioned
        debt_rate_match = re.search(r'(\d+(?:\.\d+)?)\s*%', message)
        debt_rate = float(debt_rate_match.group(1)) if debt_rate_match else 4.0
        
        investment_return = self.persona.expected_return
        difference = investment_return - debt_rate
        
        self.last_calculation = {
            "type": "debt_vs_invest",
            "inputs": {
                "debt_rate": debt_rate,
                "investment_return": investment_return
            },
            "result": difference,
            "explanation": f"Comparing {debt_rate}% debt cost vs {investment_return}% investment return"
        }
        
        if difference > 2:
            return f"💰 **Invest!** With {investment_return}% expected return vs {debt_rate}% debt cost, you have a {difference:.1f}% advantage by investing.\n\n" \
                   f"💡 *The math favors investing, but consider your risk tolerance and peace of mind.*"
        elif difference < -1:
            return f"💳 **Pay off debt!** With {debt_rate}% debt cost vs {investment_return}% expected return, paying debt saves you {abs(difference):.1f}%.\n\n" \
                   f"✅ *Guaranteed savings by paying off debt vs uncertain investment returns.*"
        else:
            return f"⚖️ **It's close!** Only {abs(difference):.1f}% difference between {debt_rate}% debt and {investment_return}% returns.\n\n" \
                   f"Consider factors like:\n• Emergency fund status\n• Risk tolerance\n• Tax implications\n• Peace of mind"
    
    def _explain_calculations(self) -> str:
        """Explain the last calculation performed"""
        if not self.last_calculation:
            return "I haven't performed any calculations yet. Ask me a financial question first!"
        
        calc = self.last_calculation
        explanation = f"📊 **Calculation Details:**\n\n"
        explanation += f"**Type:** {calc['type'].replace('_', ' ').title()}\n\n"
        
        if calc['type'] == 'retirement_age':
            explanation += f"**Formula Used:** Future Value of Annuity + Compound Interest\n"
            explanation += f"**Variables:**\n"
            explanation += f"• Current age: {calc['inputs']['current_age']}\n"
            explanation += f"• Monthly savings: ${calc['inputs']['monthly_savings']:,.0f}\n"
            explanation += f"• Current savings: ${calc['inputs']['current_savings']:,.0f}\n"
            explanation += f"• Annual return: {calc['inputs']['annual_return']*100}%\n\n"
            explanation += f"**Step-by-step:**\n"
            explanation += f"1. Calculate required nest egg (income replacement ÷ 0.04)\n"
            explanation += f"2. Project growth: FV = PV(1+r)^n + PMT[((1+r)^n-1)/r]\n"
            explanation += f"3. Find when projected savings ≥ required nest egg\n\n"
            explanation += f"**Result:** Age {calc['result']}"
        
        elif calc['type'] == 'withdrawal_longevity':
            explanation += f"**Formula Used:** Present Value of Annuity (solving for n)\n"
            explanation += f"**Variables:**\n"
            explanation += f"• Starting balance: ${calc['inputs']['balance']:,.0f}\n"
            explanation += f"• Monthly withdrawal: ${calc['inputs']['monthly_withdrawal']:,.0f}\n"
            explanation += f"• Annual return: {calc['inputs']['annual_rate']*100}%\n\n"
            explanation += f"**Formula:** n = -ln(1 - (PV × r)/PMT) / ln(1 + r)\n"
            explanation += f"**Result:** {calc['result']:.1f} years"
        
        elif calc['type'] == 'rule_of_72':
            explanation += f"**Formula Used:** Rule of 72\n"
            explanation += f"**Formula:** Years = 72 ÷ Interest Rate\n"
            explanation += f"**Calculation:** 72 ÷ {calc['inputs']['rate_percent']}% = {calc['result']:.1f} years\n\n"
            explanation += f"💡 *This is an approximation. Exact doubling time would use ln(2)/ln(1+r)*"
        
        else:
            explanation += f"**Inputs:** {calc['inputs']}\n"
            explanation += f"**Result:** {calc['result']}\n"
            explanation += f"**Explanation:** {calc['explanation']}"
        
        return explanation
    
    def _provide_general_help(self) -> str:
        """Provide general help and example questions"""
        return """🤔 **I can help you with:**

**Retirement Planning:**
• "When can I retire?"
• "How much do I need to retire?"
• "Am I saving enough?"

**Withdrawal Strategies:**
• "How long will ₹4,00,000 last if I withdraw ₹3,000/month?"
• "What's a safe withdrawal rate?"

**Savings Goals:**
• "How much should I save monthly to reach ₹1 crore?"
• "What if I want to retire 5 years earlier?"

**What-If Analysis:**
• "What if inflation is 4%?"
• "What if my returns are only 5%?"

**Financial Concepts:**
• "Explain the Rule of 72"
• "Should I pay off my mortgage or invest?"
• "Show me the calculations"

💡 **Try asking a specific question!**"""
    
    def get_summary_card(self) -> Dict[str, Any]:
        """Generate summary card data for UI"""
        if not self.onboarding_complete or not self.persona.is_complete():
            return {"status": "incomplete"}
        
        retirement_age, required_nest_egg = retirement_age_calculator(
            self.persona.age,
            self.persona.monthly_savings,
            self.persona.current_savings,
            self.persona.income_replacement_percentage / 100,
            self.persona.annual_income,
            self.persona.expected_return / 100
        )
        
        years_to_retirement = retirement_age - self.persona.age
        monthly_rate = (self.persona.expected_return / 100) / 12
        total_months = years_to_retirement * 12
        
        fv_current = future_value(self.persona.current_savings, self.persona.expected_return / 100, years_to_retirement)
        fv_savings = future_value_annuity(self.persona.monthly_savings, monthly_rate, total_months)
        projected_total = fv_current + fv_savings
        
        surplus_deficit = projected_total - required_nest_egg
        
        return {
            "status": "complete",
            "retirement_age": retirement_age,
            "years_to_retirement": years_to_retirement,
            "required_nest_egg": required_nest_egg,
            "projected_savings": projected_total,
            "surplus_deficit": surplus_deficit,
            "monthly_savings": self.persona.monthly_savings,
            "current_age": self.persona.age,
            "expected_return": self.persona.expected_return
        } 