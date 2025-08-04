# Financial Planning Agent 💰

An intelligent conversational agent that helps users create personalized retirement plans using proven financial formulas. Built with Python and Streamlit, featuring natural language Q&A, comprehensive financial calculations, and an intuitive chat interface.

## 🚀 Features

### 1. Persona Builder
- Asks 8 friendly questions to build user financial profile
- Handles various input formats (e.g., "₹75k", "75000", "75,000")
- Stores age, income, savings, goals, and risk tolerance

### 2. Formula Engine
- **Future Value**: `FV = PV × (1 + r)^n`
- **Present Value**: `PV = FV / (1 + r)^n`
- **FV of Annuity**: `FV = PMT × [(1 + r)^n – 1] / r`
- **PV of Annuity**: `PV = PMT × [1 – (1 + r)^(–n)] / r`
- **NPER**: Excel-style number of periods calculation
- **Rule of 72**: `Years ≈ 72 / rate%`

### 3. Calculator Mapping
- Replicates results from CalcXML and other online calculators
- Validated against known financial scenarios
- Handles edge cases and error conditions

### 4. Natural Language Q&A
Answers questions like:
- "When can I retire?"
- "How long will my money last if I withdraw ₹3,000/month?"
- "What if inflation is 4%?"
- "How much should I save to reach ₹1 crore?"
- "Should I pay off my mortgage or invest?"

### 5. Explain Your Work
- Shows exact formulas used
- Displays variables and step-by-step calculations
- Provides one-line explanations of the math

### 6. Interactive UI
- Clean chat interface with message history
- Real-time retirement summary card
- Progress tracking and shortfall analysis
- Quick-action buttons for common questions

## 🛠️ Setup and Installation

### Prerequisites
- Python 3.8+
- pip package manager

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd financial-planning-agent
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### 4. Run Tests
```bash
# Run all tests
pytest

# Run with detailed output
pytest -v

# Run specific test files
pytest test_financial_formulas.py
pytest test_integration.py
```

## 📖 Usage Guide

### Getting Started
1. Open the application in your browser
2. Answer the 8 onboarding questions about your financial situation
3. View your personalized retirement plan summary
4. Ask follow-up questions or explore scenarios

### Example Conversation
```
Agent: What's your current age?
User: I'm 35

Agent: What's your current annual income (before taxes)?
User: ₹75,000

Agent: How much do you currently have saved for retirement?
User: 50k

[... continues through all questions ...]

Agent: 🎯 Your Retirement Plan Summary
• Required Nest Egg: ₹1,500,000
• Projected Savings by Age 65: ₹1,247,131
• You can retire at age 67 (32 years from now)

User: What if I save ₹1,500 per month instead?
Agent: 💰 Great news! Increasing to ₹1,500/month would allow you to retire at age 63...

User: Show me the calculations
Agent: 📊 Calculation Details:
Formula Used: Future Value of Annuity + Compound Interest
Variables:
• Monthly savings: ₹1,500
• Annual return: 6%
...
```

### Sample Questions to Try
- "When can I retire?"
- "How long will ₹4,00,000 last if I withdraw ₹3,000/month?"
- "How much do I need to save monthly to reach ₹1 crore in 25 years?"
- "What if inflation is 4%?"
- "Should I pay off my 3% mortgage or invest at 7%?"
- "What's the rule of 72?"
- "Show me the calculations"

## 🏗️ Architecture

### Core Components

#### 1. Financial Formulas (`financial_formulas.py`)
Pure Python functions implementing core financial mathematics:
- Time value of money calculations
- Annuity formulas
- Retirement planning algorithms
- All functions are unit tested

#### 2. Financial Agent (`financial_agent.py`)
Main conversational agent with:
- `UserPersona` dataclass for storing user profile
- Natural language processing for questions
- Context-aware conversation handling
- Calculation explanation capabilities

#### 3. Streamlit App (`app.py`)
Web interface featuring:
- Chat-based interaction
- Real-time summary dashboard
- Session state management
- Responsive design

### Key Design Decisions

#### 1. **Pure Function Architecture**
All financial calculations are implemented as pure functions with no side effects, making them:
- Easy to test and validate
- Reusable across different contexts
- Mathematically verifiable

#### 2. **Conversational Interface**
Chose chat-based interaction over forms because:
- More engaging user experience
- Allows for natural follow-up questions
- Easier to handle various input formats
- Supports complex scenario analysis

#### 3. **Streamlit for Frontend**
Selected Streamlit over React/HTML because:
- Rapid prototyping and development
- Built-in session management
- Easy integration with Python backend
- Good enough UI for demo purposes

#### 4. **Memory and Context Management**
Agent maintains conversation context to:
- Reference previous calculations
- Provide consistent recommendations
- Enable "explain your work" functionality

### Trade-offs Made

#### 1. **Simplicity vs. Sophistication**
- **Chose**: Simple, proven formulas over complex Monte Carlo simulations
- **Rationale**: Better for user understanding and explanation
- **Trade-off**: Less sophisticated modeling of market volatility

#### 2. **Accuracy vs. Speed**
- **Chose**: Iterative calculations for retirement age vs. analytical solutions
- **Rationale**: Some formulas are complex to solve analytically
- **Trade-off**: Slightly slower but more maintainable code

#### 3. **Framework Choice**
- **Chose**: Custom agent implementation over LangChain/Agno
- **Rationale**: Full control over conversation flow and calculations
- **Trade-off**: More code to maintain, but better suited to financial math

## 🧪 Testing Strategy

### 1. Unit Tests (`test_financial_formulas.py`)
- Tests all financial formulas with known values
- Validates edge cases and error conditions
- Compares against external calculator results

### 2. Integration Tests (`test_integration.py`)
- End-to-end user scenarios
- Conversation flow testing
- Input parsing validation
- Calculator accuracy verification

### 3. Test Coverage
```bash
# Check test coverage (if you have coverage installed)
pip install coverage
coverage run -m pytest
coverage report
```

## 📊 Example Calculations

### Retirement Age Calculation
For a 35-year-old saving ₹1,000/month with 6% return:
```python
# Current savings growth: FV = PV × (1 + r)^n
fv_current = 50000 * (1.06)^30 = ₹287,175

# Monthly savings growth: FV = PMT × [(1 + r)^n – 1] / r  
fv_monthly = 1000 * [(1.005)^360 - 1] / 0.005 = ₹1,004,515

# Total at retirement: ₹1,291,690
# Required for 80% of ₹75k income: ₹1,500,000
# Shortfall: Need 2-3 more years of saving
```

### Withdrawal Longevity
For ₹4,00,000 with ₹3,000/month withdrawal at 5% return:
```python
# Using PV annuity formula solved for n
# 400000 = 3000 × [1 – (1.00417)^(-n)] / 0.00417
# Solving: n ≈ 214 months = 17.8 years
```

## 🚦 Known Limitations

1. **Market Volatility**: Uses constant returns, doesn't model market volatility
2. **Inflation**: Basic inflation modeling, doesn't handle variable rates
3. **Taxes**: Simplified tax considerations
4. **Debt Integration**: Basic debt vs. investment analysis
5. **Healthcare Costs**: Doesn't factor in healthcare inflation

## 🔮 Future Enhancements

1. **Advanced Modeling**: Monte Carlo simulations for market volatility
2. **Tax Optimization**: Detailed tax-advantaged account strategies
3. **Social Security**: Integration with Social Security benefits
4. **Healthcare Planning**: Long-term care and healthcare cost modeling
5. **Estate Planning**: Basic estate and inheritance planning
6. **Investment Allocation**: Age-based portfolio recommendations

## 📝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

