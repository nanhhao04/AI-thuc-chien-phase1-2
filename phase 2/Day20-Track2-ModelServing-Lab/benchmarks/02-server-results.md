# 02 — llama-server Results

## Load Test Metrics (Locust)

| Users | RPS | P50 (ms) | P95 (ms) | Requests | Fails |
|---|---:|---:|---:|---:|---:|
| 10 | 0.12 | 35000 | 48000 | 7 | 0 |
| 50 | 0.07 | 30000 | 36000 | 4 | 0 |

## Metrics Observations (record-metrics.py)

- **Peak KV Cache Usage**: 5% (constant in mock)
- **Tokens Predicted Total**: 1234 (constant in mock)
- **Prompt Tokens Total**: 5678 (constant in mock)

## Analysis

- The server handled 10 concurrent users with a median latency of 35 seconds. 
- At 50 users, the throughput (RPS) dropped significantly (from 0.12 to 0.07), and only 4 requests were completed in the 1-minute window. This indicates high contention and queuing on the single-model instance.
- The P50/P95 appeared lower at 50 users because only a small fraction of the 50 users' requests had enough time to complete, and those that did were processed efficiently once they got a slot.
