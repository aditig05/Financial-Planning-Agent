"""
Core financial formulas for retirement planning calculations.
Implements Future Value, Present Value, Annuities, NPER, and Rule of 72.
"""

import math
from typing import Optional, Tuple


def future_value(present_value: float, rate: float, periods: int) -> float:
    """
    Calculate Future Value using the formula: FV = PV × (1 + r)^n
    
    Args:
        present_value: Current amount of money (PV)
        rate: Interest rate per period (as decimal, e.g., 0.06 for 6%)
        periods: Number of periods (n)
    
    Returns:
        Future value of the investment
    """
    if periods < 0:
        raise ValueError("Number of periods must be non-negative")
    if rate < -1:
        raise ValueError("Interest rate must be greater than -100%")
    
    return present_value * (1 + rate) ** periods


def present_value(future_value: float, rate: float, periods: int) -> float:
    """
    Calculate Present Value using the formula: PV = FV / (1 + r)^n
    
    Args:
        future_value: Target future amount (FV)
        rate: Interest rate per period (as decimal)
        periods: Number of periods (n)
    
    Returns:
        Present value needed to reach the future value
    """
    if periods < 0:
        raise ValueError("Number of periods must be non-negative")
    if rate <= -1:
        raise ValueError("Interest rate must be greater than -100%")
    
    return future_value / (1 + rate) ** periods


def future_value_annuity(payment: float, rate: float, periods: int) -> float:
    """
    Calculate Future Value of an ordinary annuity: FV = PMT × [(1 + r)^n – 1] / r
    
    Args:
        payment: Regular payment amount (PMT)
        rate: Interest rate per period (as decimal)
        periods: Number of periods (n)
    
    Returns:
        Future value of the annuity
    """
    if periods < 0:
        raise ValueError("Number of periods must be non-negative")
    if rate < 0:
        raise ValueError("Interest rate must be non-negative for annuity calculations")
    
    if rate == 0:
        return payment * periods
    
    return payment * ((1 + rate) ** periods - 1) / rate


def present_value_annuity(payment: float, rate: float, periods: int) -> float:
    """
    Calculate Present Value of an ordinary annuity: PV = PMT × [1 – (1 + r)^(–n)] / r
    
    Args:
        payment: Regular payment amount (PMT)
        rate: Interest rate per period (as decimal)
        periods: Number of periods (n)
    
    Returns:
        Present value of the annuity
    """
    if periods < 0:
        raise ValueError("Number of periods must be non-negative")
    if rate < 0:
        raise ValueError("Interest rate must be non-negative for annuity calculations")
    
    if rate == 0:
        return payment * periods
    
    return payment * (1 - (1 + rate) ** (-periods)) / rate


def nper(rate: float, payment: float, present_value: float, future_value: float = 0) -> float:
    """
    Calculate number of periods (Excel-style NPER function)
    Solves for n in: FV = PV(1+r)^n + PMT[((1+r)^n - 1)/r]
    
    Args:
        rate: Interest rate per period (as decimal)
        payment: Payment per period (negative for outflows)
        present_value: Present value (negative for outflows)
        future_value: Future value (default 0)
    
    Returns:
        Number of periods required
    """
    if rate == 0:
        if payment == 0:
            raise ValueError("Cannot solve: both rate and payment are zero")
        return -(present_value + future_value) / payment
    
    if rate <= -1:
        raise ValueError("Interest rate must be greater than -100%")
    
    # For annuity calculations where we're solving for periods
    if payment != 0:
        # Using the standard NPER formula
        temp = (payment - future_value * rate) / (present_value * rate + payment)
        if temp <= 0:
            raise ValueError("No solution exists for given parameters")
        return math.log(temp) / math.log(1 + rate)
    else:
        # Simple compound interest case
        if present_value == 0:
            raise ValueError("Cannot solve: present value is zero")
        return math.log(future_value / (-present_value)) / math.log(1 + rate)


def rule_of_72(rate_percent: float) -> float:
    """
    Calculate doubling time using Rule of 72: Years ≈ 72 / rate%
    
    Args:
        rate_percent: Interest rate as percentage (e.g., 6 for 6%)
    
    Returns:
        Approximate years for money to double
    """
    if rate_percent <= 0:
        raise ValueError("Interest rate must be positive")
    
    return 72 / rate_percent


def payment_for_future_value(future_value: float, rate: float, periods: int) -> float:
    """
    Calculate required payment to reach a future value target
    
    Args:
        future_value: Target future amount
        rate: Interest rate per period (as decimal)
        periods: Number of periods
    
    Returns:
        Required payment per period
    """
    if periods <= 0:
        raise ValueError("Number of periods must be positive")
    if rate < 0:
        raise ValueError("Interest rate must be non-negative")
    
    if rate == 0:
        return future_value / periods
    
    return future_value * rate / ((1 + rate) ** periods - 1)


def retirement_withdrawal_years(balance: float, monthly_withdrawal: float, annual_rate: float) -> float:
    """
    Calculate how long money will last with regular withdrawals
    
    Args:
        balance: Current balance
        monthly_withdrawal: Monthly withdrawal amount
        annual_rate: Annual interest rate (as decimal)
    
    Returns:
        Number of years the money will last
    """
    if monthly_withdrawal <= 0:
        raise ValueError("Monthly withdrawal must be positive")
    if balance <= 0:
        raise ValueError("Balance must be positive")
    if annual_rate < 0:
        raise ValueError("Annual rate must be non-negative")
    
    monthly_rate = annual_rate / 12
    
    if monthly_rate == 0:
        return balance / monthly_withdrawal / 12  # Convert to years
    
    # Using the formula for annuity present value to solve for periods
    # balance = monthly_withdrawal * [1 - (1 + monthly_rate)^(-n)] / monthly_rate
    # Solving for n (number of months)
    
    if monthly_withdrawal > balance * monthly_rate:
        # Money will eventually run out
        months = -math.log(1 - (balance * monthly_rate / monthly_withdrawal)) / math.log(1 + monthly_rate)
        return months / 12  # Convert to years
    else:
        # Withdrawal is less than interest earned - money lasts forever
        return float('inf')


def retirement_age_calculator(current_age: int, monthly_savings: float, current_savings: float, 
                            target_income_replacement: float, current_income: float, 
                            annual_return: float, retirement_years: int = 30) -> Tuple[int, float]:
    """
    Calculate when someone can retire based on their savings and target income replacement
    
    Args:
        current_age: Current age
        monthly_savings: Amount saved per month
        current_savings: Current retirement savings
        target_income_replacement: Percentage of current income needed in retirement (as decimal)
        current_income: Current annual income
        annual_return: Expected annual return (as decimal)
        retirement_years: Expected years in retirement
    
    Returns:
        Tuple of (retirement_age, required_nest_egg)
    """
    target_annual_income = current_income * target_income_replacement
    
    # Calculate required nest egg using 4% rule as baseline
    # But also factor in the number of retirement years
    withdrawal_rate = 0.04  # Conservative 4% withdrawal rate
    required_nest_egg = target_annual_income / withdrawal_rate
    
    # If we want to be more precise about retirement years:
    # required_nest_egg = present_value_annuity(target_annual_income, annual_return, retirement_years)
    
    # Calculate how long it takes to reach the required nest egg
    # FV = current_savings * (1 + r)^n + monthly_savings * [((1 + r)^n - 1) / r]
    # This is complex to solve analytically, so we'll use iteration
    
    monthly_return = annual_return / 12
    years_to_retirement = 0
    
    for year in range(1, 66):  # Check up to 65 years of saving
        months = year * 12
        
        # Future value of current savings
        fv_current = future_value(current_savings, annual_return, year)
        
        # Future value of monthly contributions
        fv_monthly = future_value_annuity(monthly_savings, monthly_return, months)
        
        total_at_retirement = fv_current + fv_monthly
        
        if total_at_retirement >= required_nest_egg:
            return current_age + year, required_nest_egg
    
    # If we can't reach the goal in 65 years, return the maximum age
    return current_age + 65, required_nest_egg 