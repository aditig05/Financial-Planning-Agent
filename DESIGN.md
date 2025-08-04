# Financial Planning Agent - Design Document

## Architecture Overview

The Financial Planning Agent is built with a **three-tier architecture** that separates concerns for maintainability and testability:

1. **Core Financial Engine** (`financial_formulas.py`) - Pure mathematical functions
2. **Conversational Agent** (`financial_agent.py`) - Business logic and natural language processing  
3. **Web Interface** (`app.py`) - User interface and session management

## Key Design Decisions

### 1. Pure Function Architecture for Financial Calculations

**Decision**: Implement all financial formulas as pure Python functions with no side effects.

**Rationale**: 
- Enables comprehensive unit testing with predictable inputs/outputs
- Makes calculations easily verifiable against external calculators
- Allows reuse across different interfaces (CLI, web, API)
- Simplifies debugging and mathematical verification

**Trade-off**: More verbose than using a financial library, but provides full control and transparency.

### 2. Custom Agent vs. LangChain/Agno Framework

**Decision**: Built a custom conversational agent rather than using LangChain or Agno.

**Rationale**:
- Financial planning requires precise mathematical calculations, not LLM inference
- Need deterministic responses for financial advice
- Full control over conversation flow and persona building
- Simpler to test and validate financial logic
- No dependency on external LLM APIs for core functionality

**Trade-off**: More development effort, but better suited for financial domain requirements.

### 3. Streamlit for Frontend

**Decision**: Used Streamlit instead of React or plain HTML.

**Rationale**:
- Rapid prototyping and development
- Built-in session state management
- Easy integration with Python backend
- Good enough UI for demonstration purposes
- No need for separate API layer

**Trade-off**: Less customizable than React, but much faster to implement for MVP.

### 4. Persona-Driven Conversation Flow

**Decision**: Structured onboarding with 8 specific questions rather than free-form conversation.

**Rationale**:
- Ensures we gather all required information for calculations
- Provides better user experience with clear progression
- Easier to validate and handle edge cases
- Maintains conversation focus on financial planning

**Trade-off**: Less flexible than completely open-ended chat, but more reliable for collecting financial data.

### 5. Context-Aware Question Handling

**Decision**: Implemented pattern-based natural language processing rather than using an NLP library.

**Rationale**:
- Financial questions follow predictable patterns
- Deterministic responses for financial advice
- Easier to debug and maintain
- No dependency on external ML models
- Faster response times

**Trade-off**: Less sophisticated language understanding, but more reliable for financial domain.

## Technical Implementation Details

### Financial Formula Validation

All formulas are validated against known financial calculators:
- CalcXML retirement calculators
- Excel financial functions (NPER, PV, FV)
- Standard financial textbook examples

### Error Handling Strategy

**Input Validation**: Multiple parsing strategies for user inputs (currency formats, percentages)
**Graceful Degradation**: Clear error messages when calculations can't be performed
**Edge Cases**: Handled scenarios like infinite money longevity, zero rates, etc.

### Testing Approach

**Unit Tests**: Every financial formula tested with known values
**Integration Tests**: End-to-end user scenarios from onboarding to Q&A
**Calculator Mapping**: Verification against external financial tools

### Memory and Context Management

**Conversation History**: Maintains full conversation for context
**Last Calculation**: Stores most recent calculation for "explain your work" feature
**Persona Persistence**: User profile maintained throughout session
**Calculation Context**: References previous calculations in follow-up questions

## Performance Considerations

### Calculation Speed
- All formulas use closed-form solutions where possible
- Iterative methods only for complex retirement age calculations
- No external API calls for core functionality

### UI Responsiveness
- Streamlit session state for fast UI updates
- Calculations performed synchronously (fast enough for financial math)
- Progressive enhancement with loading indicators

## Security and Privacy

### Data Handling
- No persistent storage of user financial data
- Session-based memory only
- No external data transmission
- Local calculation only

### Input Sanitization
- Validation of all numerical inputs
- Prevention of calculation errors through bounds checking
- Clear error messages for invalid inputs

## Scalability Considerations

### Current Limitations
- Single-user sessions only
- No database persistence
- No user authentication
- Limited to retirement planning scenarios

### Future Extensibility
- Modular formula engine allows easy addition of new calculations
- Agent conversation patterns can be extended for new question types
- Web interface can be enhanced without changing core logic
- API layer could be added for multi-client support

## Trade-offs Summary

| Decision | Benefit | Cost |
|----------|---------|------|
| Pure Functions | Testability, Reliability | More code to write |
| Custom Agent | Domain-specific control | No framework benefits |
| Streamlit UI | Rapid development | Limited customization |
| Pattern Matching NLP | Deterministic responses | Less sophisticated |
| Session-only storage | Privacy, simplicity | No persistence |

## Conclusion

The architecture prioritizes **reliability and accuracy** over sophistication, which is appropriate for financial planning software where trust and transparency are paramount. The modular design allows for future enhancements while maintaining the core principle of providing accurate, explainable financial calculations. 