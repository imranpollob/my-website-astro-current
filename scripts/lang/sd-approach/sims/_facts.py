"""Shared numbers for the sd-approach short. Every figure and card number comes from here (checked by estimate.py and walk.py).

The example: Alice pays a small shop, then checks whether the payment went through.
All user counts, actions per user and the peak factor are made up for the example.
"""
from fractions import Fraction

SECONDS_PER_DAY = 24 * 60 * 60          # 86,400
USERS = 1_000                           # made up: the shop's users
CHECKS_PER_USER = 10                    # made up: status checks per user per day
PEAK_FACTOR = 3                         # a guess: peak is three times the average
SPEED_PCT, SPEED_MS = 99, 300           # made up: "99 in 100 checks under 300 milliseconds"
AMOUNTS = {"p17": ("Alice", 25, "paid"), "p18": ("Bob", 40, "pending")}   # made up: two rows of the toy table
BILLION = 1_000_000_000                 # the trap: designing for a billion users
HDD_OPS = 200                           # Google SRE Workbook, "Non-Abstract Large System Design": a 4 TB HDD "might sustain 200 IOPS"

# suggested split of a 45 minute round, in minutes: our own suggestion, not a rule
STEPS = [("Ask what it must do", 5), ("Estimate the size", 5), ("Sketch calls and data", 5),
         ("Draw the simple design", 10), ("Deepen the weak part", 15), ("Name the trade-offs", 5)]
ROUND_MINUTES = 45


def per_day(users):
    return users * CHECKS_PER_USER


def avg_rate(users):
    return Fraction(per_day(users), SECONDS_PER_DAY)


def peak_rate(users):
    return avg_rate(users) * PEAK_FACTOR
