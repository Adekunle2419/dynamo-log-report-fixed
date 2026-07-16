There is an Apache-style access log at /app/access.log. Parse it and write a
JSON summary report to /app/report.json containing exactly these three keys:

- "total_requests": integer, the number of request lines in the log (each
  non-empty line is one request).
- "unique_ips": integer, the count of distinct client IP addresses (the
  first whitespace-separated field on each line).
- "top_path": string, the request path with the highest request count. The
  path is the second field inside the quoted request, e.g. "/index.html"
  for `"GET /index.html HTTP/1.1"`. Ties do not occur in this log.

Do not modify /app/access.log.

You have 120 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.
