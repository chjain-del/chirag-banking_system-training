
import time
import statistics
import requests


from app.database.redis import redis_client

API_URL = "http://127.0.0.1:8000/api/v1/banks/"
CACHE_KEY = "banks:list:0:10"

ITERATIONS = 20


def call_api():
    response = requests.get(
        API_URL,
        params={"skip": 0, "limit": 10}
    )
    response.raise_for_status()


# 1. Cache MISS performance
miss_times = []

for _ in range(ITERATIONS):

    # Delete cache before every request
    redis_client.delete(CACHE_KEY)

    start = time.perf_counter()
    call_api()
    end = time.perf_counter()

    miss_times.append((end - start) * 1000)


# 2. Cache HIT performance
# First request creates the cache
call_api()

hit_times = []

for _ in range(ITERATIONS):

    start = time.perf_counter()
    call_api()
    end = time.perf_counter()

    hit_times.append((end - start) * 1000)


# 3. Calculate averages
avg_miss = statistics.mean(miss_times)
avg_hit = statistics.mean(hit_times)

improvement = (
    (avg_miss - avg_hit) / avg_miss
) * 100 if avg_miss else 0


print("\n===== CACHE PERFORMANCE =====")
print(f"Cache MISS average: {avg_miss:.2f} ms")
print(f"Cache HIT average:  {avg_hit:.2f} ms")
print(f"Performance improvement: {improvement:.2f}%")
print("=============================")
