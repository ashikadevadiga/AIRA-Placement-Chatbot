def check_eligibility(cgpa, backlogs, min_cgpa, max_backlogs):

    if not 0 <= cgpa <= 10:
        return "Invalid CGPA. Enter a value between 0 and 10."

    if backlogs < 0 or max_backlogs < 0:
        return "Backlog count cannot be negative."

    if not 0 <= min_cgpa <= 10:
        return "Invalid company CGPA requirement."

    if cgpa >= min_cgpa and backlogs <= max_backlogs:
        return (
            "Eligible for this placement drive!\n"
            f"Your CGPA: {cgpa}\n"
            f"Your active backlogs: {backlogs}"
        )

    reasons = []

    if cgpa < min_cgpa:
        reasons.append(f"Required minimum CGPA: {min_cgpa}")

    if backlogs > max_backlogs:
        reasons.append(f"Maximum allowed active backlogs: {max_backlogs}")

    return "Not eligible.\n" + "\n".join(reasons)
