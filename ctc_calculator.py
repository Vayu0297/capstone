"""
CTC (Cost to Company) Calculator
Calculates CTC based on various components
"""

def calculate_ctc(base_salary, allowances=None, bonuses=None, benefits=None):
    """
    Calculate total CTC from components
    
    Args:
        base_salary: Base salary in LPA (Lakhs Per Annum)
        allowances: Dictionary of allowances (HRA, transport, etc.) in LPA
        bonuses: Dictionary of bonuses (annual, performance, etc.) in LPA
        benefits: Dictionary of benefits (insurance, PF, etc.) in LPA
    
    Returns:
        Dictionary with breakdown and total CTC
    """
    if allowances is None:
        allowances = {}
    if bonuses is None:
        bonuses = {}
    if benefits is None:
        benefits = {}
    
    # Calculate total allowances
    total_allowances = sum(allowances.values()) if allowances else 0
    
    # Calculate total bonuses
    total_bonuses = sum(bonuses.values()) if bonuses else 0
    
    # Calculate total benefits
    total_benefits = sum(benefits.values()) if benefits else 0
    
    # Calculate CTC
    total_ctc = base_salary + total_allowances + total_bonuses + total_benefits
    
    return {
        'base_salary': base_salary,
        'allowances': allowances,
        'total_allowances': total_allowances,
        'bonuses': bonuses,
        'total_bonuses': total_bonuses,
        'benefits': benefits,
        'total_benefits': total_benefits,
        'total_ctc': round(total_ctc, 2),
        'breakdown': {
            'Base Salary': base_salary,
            **{f'Allowance - {k}': v for k, v in allowances.items()},
            **{f'Bonus - {k}': v for k, v in bonuses.items()},
            **{f'Benefit - {k}': v for k, v in benefits.items()}
        }
    }


def calculate_in_hand_salary(ctc_breakdown, pf_percentage=12, tax_slab=0.1):
    """
    Calculate in-hand salary from CTC
    
    Args:
        ctc_breakdown: Output from calculate_ctc function
        pf_percentage: PF percentage (default 12%)
        tax_slab: Tax percentage (default 10%)
    
    Returns:
        Dictionary with in-hand salary breakdown
    """
    base_salary = ctc_breakdown['base_salary']
    
    # Calculate PF (Employee contribution)
    pf_employee = (base_salary * pf_percentage) / 100
    
    # Calculate taxable income (simplified)
    taxable_income = base_salary + ctc_breakdown['total_allowances']
    
    # Calculate tax
    tax = taxable_income * tax_slab
    
    # Calculate in-hand salary
    in_hand = taxable_income - pf_employee - tax
    
    return {
        'gross_salary': taxable_income,
        'pf_contribution': round(pf_employee, 2),
        'tax_deduction': round(tax, 2),
        'in_hand_salary': round(in_hand, 2),
        'monthly_in_hand': round(in_hand / 12, 2)
    }


def estimate_ctc_from_components(base_salary, experience_years=0, location='metro', role='developer'):
    """
    Estimate CTC based on base salary and other factors
    
    Args:
        base_salary: Base salary in LPA
        experience_years: Years of experience
        location: Location type ('metro', 'tier1', 'tier2')
        role: Job role
    
    Returns:
        Estimated CTC breakdown
    """
    # Location multipliers for allowances
    location_multipliers = {
        'metro': 1.2,
        'tier1': 1.1,
        'tier2': 1.0
    }
    
    multiplier = location_multipliers.get(location.lower(), 1.0)
    
    # Calculate HRA (typically 40-50% of base in metros)
    hra_percentage = 0.4 if location.lower() == 'metro' else 0.3
    hra = base_salary * hra_percentage * multiplier
    
    # Transport allowance (typically 1-2 LPA)
    transport = 1.5 * multiplier
    
    # Medical allowance (typically 0.5-1 LPA)
    medical = 0.75 * multiplier
    
    # Performance bonus (typically 10-20% of base)
    bonus_percentage = min(0.1 + (experience_years * 0.02), 0.2)
    performance_bonus = base_salary * bonus_percentage
    
    # Benefits (insurance, PF employer contribution, etc.)
    # Typically 15-20% of base
    benefits_total = base_salary * 0.15
    
    allowances = {
        'HRA': round(hra, 2),
        'Transport': round(transport, 2),
        'Medical': round(medical, 2)
    }
    
    bonuses = {
        'Performance Bonus': round(performance_bonus, 2)
    }
    
    benefits = {
        'Insurance & Benefits': round(benefits_total, 2)
    }
    
    return calculate_ctc(base_salary, allowances, bonuses, benefits)


def parse_salary_range(salary_range_str):
    """
    Parse salary range string to min and max values
    
    Args:
        salary_range_str: String like "5-10 LPA" or "₹5-10 Lakhs"
    
    Returns:
        Tuple of (min_salary, max_salary) in LPA
    """
    import re
    
    # Remove currency symbols and common words
    cleaned = salary_range_str.lower().replace('₹', '').replace('rs', '').replace('lpa', '').replace('lakhs', '').replace('lakh', '').strip()
    
    # Extract numbers
    numbers = re.findall(r'\d+\.?\d*', cleaned)
    
    if len(numbers) >= 2:
        return (float(numbers[0]), float(numbers[1]))
    elif len(numbers) == 1:
        return (float(numbers[0]), float(numbers[0]))
    else:
        return (None, None)

