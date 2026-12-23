"""Two ordering rules on the same waiting line. Tips are made up."""
line = [("Alice", 1), ("Bob", 5)]                # (who, tip), in order of arrival
first_come = list(line)
highest_tip = sorted(line, key=lambda t: -t[1])  # stable: equal tips keep arrival order
assert first_come[0][0] == "Alice" and highest_tip[0][0] == "Bob"
for who, tip in line:
    print(f"arrives {who} tip {tip}")
print(f"first come goes first {first_come[0][0]}")
print(f"highest tip goes first {highest_tip[0][0]}")
