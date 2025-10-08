import numpy as np
import re

def parse_days_late(note):
    """Extracts the integer number of days late from a string."""
    if not isinstance(note, str):
        return 0
    # Use regex to find the first number in the string
    match = re.search(r'\d+', note)
    if match:
        return int(match.group(0))
    return 0

def assign_letter_grade(grade):
    """Assigns a letter grade based on a final numerical score."""
    if grade >= 90: return 'A'
    if grade >= 80: return 'B'
    if grade >= 70: return 'C'
    if grade >= 60: return 'D'
    return 'F'