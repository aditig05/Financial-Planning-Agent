"""
Unit tests for financial formulas module.
Tests all core financial calculations with known values and edge cases.
"""

import pytest
import math
from financial_formulas import (
    future_value, present_value, future_value_annuity, present_value_annuity,
    nper, rule_of_72, payment_for_future_value, retirement_withdrawal_years,
    retirement_age_calculator
)


class TestFutureValue:
    def test_basic_calculation(self):
        # $1000 at 6% for 10 years should be $1790.85
        result = future_value(1000, 0.06, 10)
        assert abs(result - 1790.85) < 0.01
    
    def test_zero_rate(self):
        # With 0% rate, future value should equal present value
        result = future_value(1000, 0, 10)
        assert result == 1000
    
    def test_zero_periods(self):
        # With 0 periods, future value should equal present value
        result = future_value(1000, 0.06, 0)
        assert result == 1000
    
    def test_negative_periods_raises_error(self):
        with pytest.raises(ValueError):
            future_value(1000, 0.06, -1)
    
    def test_invalid_rate_raises_error(self):
        with pytest.raises(ValueError):
            future_value(1000, -1.5, 10)  # -150% rate


class TestPresentValue:
    def test_basic_calculation(self):
        # To get $1790.85 in 10 years at 6%, need $1000 today
        result = present_value(1790.85, 0.06, 10)
        assert abs(result - 1000) < 0.01
    
    def test_zero_rate(self):
        # With 0% rate, present value should equal future value
        result = present_value(1000, 0, 10)
        assert result == 1000
    
    def test_zero_periods(self):
        # With 0 periods, present value should equal future value
        result = present_value(1000, 0.06, 0)
        assert result == 1000


class TestFutureValueAnnuity:
    def test_basic_calculation(self):
        # $100/month for 10 years at 6% annually (0.5% monthly) = $16,387.93
        monthly_rate = 0.06 / 12
        result = future_value_annuity(100, monthly_rate, 120)
        assert abs(result - 16387.93) < 1.0
    
    def test_zero_rate(self):
        # With 0% rate, should be payment * periods
        result = future_value_annuity(100, 0, 120)
        assert result == 12000
    
    def test_single_payment(self):
        # Single payment should equal the payment amount
        result = future_value_annuity(100, 0.06, 1)
        assert abs(result - 100) < 0.01  # Allow for floating point precision


class TestPresentValueAnnuity:
    def test_basic_calculation(self):
        # To withdraw $1000/month for 20 years at 6% annually
        monthly_rate = 0.06 / 12
        result = present_value_annuity(1000, monthly_rate, 240)
        assert abs(result - 139580.77) < 10.0  # Allow some rounding
    
    def test_zero_rate(self):
        # With 0% rate, should be payment * periods
        result = present_value_annuity(1000, 0, 240)
        assert result == 240000


class TestNPER:
    def test_basic_annuity_calculation(self):
        # How long to save $1000/month at 6% to reach $100,000?
        monthly_rate = 0.06 / 12
        result = nper(monthly_rate, -1000, 0, 100000)
        expected_months = abs(result)
        assert abs(expected_months - 81.3) < 2.0  # About 81 months
    
    def test_zero_rate(self):
        # With 0% rate, simple division
        result = nper(0, -1000, 0, 100000)
        assert result == 100  # 100 payments of $1000


class TestRuleOf72:
    def test_basic_calculation(self):
        # At 6%, money should double in 12 years
        result = rule_of_72(6)
        assert result == 12
    
    def test_eight_percent(self):
        # At 8%, money should double in 9 years
        result = rule_of_72(8)
        assert result == 9
    
    def test_negative_rate_raises_error(self):
        with pytest.raises(ValueError):
            rule_of_72(-6)
    
    def test_zero_rate_raises_error(self):
        with pytest.raises(ValueError):
            rule_of_72(0)


class TestPaymentForFutureValue:
    def test_basic_calculation(self):
        # To save $100,000 in 10 years at 6%
        monthly_rate = 0.06 / 12
        result = payment_for_future_value(100000, monthly_rate, 120)
        assert abs(result - 610.20) < 1.0  # About $610/month
    
    def test_zero_rate(self):
        # With 0% rate, should be future_value / periods
        result = payment_for_future_value(100000, 0, 120)
        assert abs(result - 833.33) < 0.01


class TestRetirementWithdrawalYears:
    def test_basic_calculation(self):
        # $400,000 with $3,000/month withdrawal at 5% annual rate
        result = retirement_withdrawal_years(400000, 3000, 0.05)
        assert abs(result - 16.3) < 1.0  # About 16.3 years
    
    def test_zero_rate(self):
        # With 0% rate, simple division
        result = retirement_withdrawal_years(400000, 3000, 0)
        expected_years = 400000 / 3000 / 12
        assert abs(result - expected_years) < 0.01
    
    def test_sustainable_withdrawal(self):
        # If withdrawal is less than interest earned
        result = retirement_withdrawal_years(400000, 1000, 0.05)
        assert result == float('inf')


class TestRetirementAgeCalculator:
    def test_basic_calculation(self):
        # 35-year-old saving $1000/month, 6% return, 80% income replacement
        current_age = 35
        monthly_savings = 1000
        current_savings = 50000
        target_replacement = 0.8
        current_income = 75000
        annual_return = 0.06
        
        retirement_age, nest_egg = retirement_age_calculator(
            current_age, monthly_savings, current_savings,
            target_replacement, current_income, annual_return
        )
        
        # Should be able to retire sometime between 60-70 (conservative estimate)
        assert 60 <= retirement_age <= 70
        assert nest_egg > 1000000  # Should need at least $1M


class TestFormulasAgainstKnownCalculators:
    """Test against known results from online calculators like CalcXML"""
    
    def test_retirement_age_scenario(self):
        """Test: 35 year old, saves $1000/month, expects 6% return"""
        # This should match CalcXML retirement calculator results
        current_age = 35
        monthly_savings = 1000
        current_savings = 10000
        annual_return = 0.06
        
        # Calculate future value after 30 years (to age 65)
        years = 30
        months = years * 12
        monthly_rate = annual_return / 12
        
        fv_current = future_value(current_savings, annual_return, years)
        fv_monthly = future_value_annuity(monthly_savings, monthly_rate, months)
        total = fv_current + fv_monthly
        
        # Should be around $1.06M (calculated result)
        assert abs(total - 1062000) < 50000
    
    def test_savings_longevity_scenario(self):
        """Test: Retired with $400K, withdraw $3K/month at 5%"""
        # This should match "How long will my money last" calculators
        years = retirement_withdrawal_years(400000, 3000, 0.05)
        
        # Should last approximately 16-17 years
        assert 16 <= years <= 17
    
    def test_savings_target_scenario(self):
        """Test: How much to save monthly to reach $1M in 25 years"""
        # At 7% return
        annual_rate = 0.07
        monthly_rate = annual_rate / 12
        years = 25
        months = years * 12
        target = 1000000
        
        monthly_payment = payment_for_future_value(target, monthly_rate, months)
        
        # Should be around $1,200-1,300 per month
        assert 1200 <= monthly_payment <= 1300


if __name__ == "__main__":
    pytest.main([__file__]) 