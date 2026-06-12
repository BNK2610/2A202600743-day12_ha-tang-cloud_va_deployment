# Day 12 Lab - Mission Answers

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found

1. Secret và database URL được đặt trực tiếp trong code. Cách này dễ làm lộ thông tin khi push lên GitHub hoặc chia sẻ source.
2. Port, host và debug mode bị cố định trong code. Khi deploy lên Railway/Render, platform thường inject `PORT` qua environment variable.
3. App bind vào `localhost`, nên container hoặc cloud platform bên ngoài container khó truy cập được.
4. Dùng `print()` để log, bao gồm cả log ra secret. Production cần structured logging và không log dữ liệu nhạy cảm.
5. Không có `/health` và `/ready`, nên platform/load balancer không biết service còn sống và sẵn sàng nhận traffic hay không.
6. Không có graceful shutdown, request đang chạy có thể bị ngắt đột ngột khi container bị stop/restart.
7. Không có input validation rõ ràng cho request body.

### Exercise 1.2: Chạy basic version

Basic version có thể chạy local, nhưng chưa production-ready vì vẫn phụ thuộc vào cấu hình cố định trên máy developer, thiếu health/readiness, thiếu quản lý secret và thiếu lifecycle handling.

### Exercise 1.3: Comparison table

| Feature | Develop | Production | Why Important? |
|---|---|---|---|
| Config | Cố định trong code | Đọc từ environment variables | Dễ deploy nhiều môi trường mà không sửa code |
| Secret | Nằm trong source/log | Đưa qua env/platform secret manager | Giảm rủi ro lộ key |
| Host/Port | `localhost:8000` | `0.0.0.0` và `PORT` từ env | Container/cloud cần nhận traffic từ bên ngoài |
| Health check | Không có | Có `/health` | Platform biết khi nào cần restart container |
| Readiness | Không có | Có `/ready` | Load balancer chỉ route traffic khi app sẵn sàng |
| Logging | `print()` | JSON structured logging | Dễ search, monitor và debug trên cloud |
| Shutdown | Tắt đột ngột | Có lifecycle/SIGTERM handling | Giảm lỗi khi rolling deploy hoặc scale down |

## Part 2: Docker

### Exercise 2.1: Dockerfile questions

1. Base image của bản develop là `python:3.11`.
2. Working directory là `/app`.
3. `COPY requirements.txt` trước để tận dụng Docker layer cache. Khi code đổi nhưng dependencies không đổi, Docker không cần cài lại package.
4. `CMD` là command mặc định có thể override khi chạy container. `ENTRYPOINT` định nghĩa executable chính và thường dùng khi muốn container luôn chạy một chương trình cố định.

### Exercise 2.3: Multi-stage build

Stage 1 cài dependencies trong môi trường builder. Stage 2 chỉ copy phần runtime cần thiết sang image cuối, chạy bằng non-root user và dùng base slim. Vì image cuối không chứa compiler/cache/build tools nên nhỏ hơn và an toàn hơn.

### Exercise 2.4: Docker Compose stack

Architecture final project:

```mermaid
flowchart LR
    Client["Client"] --> Nginx["Nginx load balancer"]
    Nginx --> Agent1["Agent instance"]
    Nginx --> Agent2["Agent instance"]
    Nginx --> Agent3["Agent instance"]
    Agent1 --> Redis["Redis"]
    Agent2 --> Redis
    Agent3 --> Redis
```

Services được start: `agent`, `redis`, `nginx`. Nginx nhận traffic ở port public local, route vào các agent instance. Agent dùng Redis để lưu rate limit, cost usage và conversation history, nên khi scale nhiều instance vẫn không phụ thuộc memory riêng của từng container.

## Part 3: Cloud Deployment

### Exercise 3.1: Railway deployment

- URL: `<YOUR_PUBLIC_URL>`
- Screenshot: `screenshots/deployment-dashboard.png`
- Ghi chú: các secret như `AGENT_API_KEY`, `OPENAI_API_KEY`, `REDIS_URL` phải set trên Railway Variables, không commit vào repo.

### Exercise 3.2: Render deployment

Render có thể deploy bằng `render.yaml`. Các biến nhạy cảm dùng `sync: false` hoặc `generateValue`, không ghi giá trị thật vào file.

### Exercise 3.3: GCP Cloud Run

Cloud Run phù hợp khi cần container serverless, autoscaling và CI/CD qua Cloud Build. `cloudbuild.yaml` build/push image, còn `service.yaml` mô tả service, env và policy deploy.

## Part 4: API Security

### Exercise 4.1: API Key authentication

API key được kiểm tra trong `app/auth.py`, hàm `verify_api_key`. Nếu thiếu hoặc sai key, API trả về `401`. Key được rotate bằng cách đổi biến môi trường `AGENT_API_KEY` trên platform rồi redeploy/restart service, không sửa code.

### Exercise 4.2: JWT authentication

JWT flow gồm bước login để nhận token, sau đó client gửi `Authorization: Bearer <token>` ở các request cần bảo vệ. Token nên có expiry ngắn, secret lấy từ env, và không log token.

### Exercise 4.3: Rate limiting

Final project dùng fixed-window rate limiting trong Redis theo API key đã hash. Limit mặc định là `RATE_LIMIT_PER_MINUTE=10`. Khi vượt limit, API trả về `429` và header `Retry-After`.

Để bypass cho admin, có thể thêm claim/role trong auth layer hoặc allowlist API key admin qua environment/platform secret. Không nên hardcode admin key trong code.

### Exercise 4.4: Cost guard implementation

Cost guard nằm trong `app/cost_guard.py`. Logic:

1. Estimate cost dựa trên input/output tokens.
2. Hash API key để tạo Redis key theo tháng.
3. Đọc spending hiện tại trong Redis.
4. Nếu tổng mới vượt `MONTHLY_BUDGET_USD`, trả về `402`.
5. Nếu còn budget, tăng spending bằng `incrbyfloat` và set TTL dài hơn một tháng.

## Part 5: Scaling & Reliability

### Exercise 5.1: Health checks

`GET /health` là liveness probe, trả thông tin app còn chạy, version, uptime và trạng thái LLM. `GET /ready` là readiness probe, kiểm tra app đã startup xong và Redis có phản hồi `PING`.

### Exercise 5.2: Graceful shutdown

App dùng FastAPI lifespan để set readiness false khi shutdown và đăng ký SIGTERM handler để log signal. Uvicorn được cấu hình `timeout_graceful_shutdown=30` khi chạy trực tiếp, giúp request đang xử lý có thời gian hoàn tất.

### Exercise 5.3: Stateless design

Conversation history không lưu trong biến memory của process. Final project lưu history vào Redis theo `history:<user_id>`, nên nhiều agent instance có thể đọc/ghi cùng một state.

### Exercise 5.4: Load balancing

`docker-compose.yml` có service `nginx` đứng trước `agent`. Khi chạy `docker compose up --scale agent=3`, Nginx route request tới service `agent` qua Docker DNS. Header `X-Served-By` giúp quan sát request được phục vụ bởi upstream nào.

### Exercise 5.5: Test stateless

Kỳ vọng khi một agent instance bị restart, conversation history vẫn còn vì state nằm trong Redis. Đây là điều kiện quan trọng để scale ngang và rolling deploy.

## Part 6: Final Project

Final project nằm trong `06-lab-complete` và đã gồm:

- REST API `/ask`
- API key authentication
- Rate limiting bằng Redis
- Monthly cost guard bằng Redis
- Conversation history bằng Redis
- `/health` và `/ready`
- Docker multi-stage build
- Docker Compose gồm agent, Redis, Nginx
- Config từ environment variables
- Structured JSON logging
- Railway/Render deployment config

Các giá trị thật cần điền sau deploy:

- Public URL
- Platform đã chọn
- Screenshot dashboard
- Screenshot service running
- Screenshot kết quả gọi API
