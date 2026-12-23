"""Made-up sizes for the example."""
import _facts as f

book = f.RESTING * f.BYTES
day = f.AVERAGE_ALL * f.BYTES * 86_400
assert book == 200_000_000                    # "two hundred megabytes"
assert 34.5e9 < day < 35e9                    # "about thirty five gigabytes a day"
print(f"busiest market peak per second {f.PEAK_PER_MARKET}")
print(f"orders resting {f.RESTING}")
print(f"bytes per order {f.BYTES}")
print(f"book megabytes {book // 10**6}")
print(f"exchange average per second {f.AVERAGE_ALL}")
print(f"log gigabytes per day {day / 1e9:.2f}")
