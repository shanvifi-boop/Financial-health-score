def emergency_fund_score(months_covered):
    if months_covered >= 6:
        return 20
    elif months_covered >= 4:
        return 15
    elif months_covered >= 2:
        return 8
    return 0


def emi_burden_score(total_emi, income):
    ratio = total_emi / income if income else 0
    if ratio <= 0.30:
        return 25
    elif ratio <= 0.40:
        return 15
    elif ratio <= 0.50:
        return 5
    return 0


def savings_rate_score(savings, income):
    ratio = savings / income if income else 0
    if ratio >= 0.25:
        return 20
    elif ratio >= 0.15:
        return 12
    elif ratio >= 0.05:
        return 5
    return 0


def insurance_score(health, life):
    if health and life:
        return 15
    elif health or life:
        return 8
    return 0


def income_growth_score(growth_rate):
    if growth_rate >= 8:
        return 10
    elif growth_rate >= 4:
        return 6
    elif growth_rate > 0:
        return 2
    return 0


def career_momentum_score(skill_added, years_since_promotion):
    if skill_added and years_since_promotion <= 3:
        return 10
    elif skill_added or years_since_promotion <= 3:
        return 6
    return 0


def calculate_health_score(data):
    breakdown = {}

    breakdown["emergency_fund"] = emergency_fund_score(
        data["emergency_months"]
    )
    breakdown["emi_burden"] = emi_burden_score(
        data["total_emi"], data["income"]
    )
    breakdown["savings_rate"] = savings_rate_score(
        data["savings"], data["income"]
    )
    breakdown["insurance"] = insurance_score(
        data["health_insurance"], data["life_insurance"]
    )
    breakdown["income_growth"] = income_growth_score(
        data["income_growth"]
    )
    breakdown["career_momentum"] = career_momentum_score(
        data["skill_added"],
        data["years_since_promotion"]
    )

    total_score = min(sum(breakdown.values()), 100)

    if total_score >= 80:
        category = "Excellent"
    elif total_score >= 60:
        category = "Good"
    elif total_score >= 40:
        category = "Average"
    else:
        category = "Needs Improvement"

    return {
        "score": total_score,
        "category": category,
        "breakdown": breakdown
    }

