"""How many log lines one busy service writes. Made-up traffic, one line per request."""
REQUESTS_PER_SECOND = 2000
LINES_PER_DAY = REQUESTS_PER_SECOND * 86_400

assert LINES_PER_DAY == 172_800_000

if __name__ == "__main__":
    print(f"{REQUESTS_PER_SECOND} requests a second, one line each: {LINES_PER_DAY:,} lines a day")
