# Deployment Information

## Public URL

`https://day12-agent-deployment-fkgr.onrender.com`

## Platform

`Render + Upstash Redis`

## Environment Variables Set

- `PORT`
- `REDIS_URL`
- `AGENT_API_KEY`
- `OPENAI_API_KEY` nếu dùng LLM thật
- `RATE_LIMIT_PER_MINUTE`
- `MONTHLY_BUDGET_USD`
- `LOG_LEVEL` nếu platform cần cấu hình log riêng

Không commit giá trị thật của các biến trên vào repo.

## Test Commands

### PowerShell setup

```powershell
$env:PUBLIC_URL="https://day12-agent-deployment-fkgr.onrender.com"
$env:AGENT_API_KEY="<YOUR_API_KEY_FROM_PLATFORM>"
$env:USER_ID="<YOUR_TEST_USER_ID>"
$env:QUESTION="<YOUR_QUESTION>"
```

### Health Check

```powershell
curl "$env:PUBLIC_URL/health"
```

Expected: response có `status` là `ok`.

### Readiness Check

```powershell
curl "$env:PUBLIC_URL/ready"
```

Expected: response có `ready` là `true`.

### Authentication Required

```powershell
curl -X POST "$env:PUBLIC_URL/ask" `
  -H "Content-Type: application/json" `
  -d "{`"user_id`":`"$env:USER_ID`",`"question`":`"$env:QUESTION`"}"
```

Expected: `401`.

### API Test With Authentication

```powershell
curl -X POST "$env:PUBLIC_URL/ask" `
  -H "X-API-Key: $env:AGENT_API_KEY" `
  -H "Content-Type: application/json" `
  -d "{`"user_id`":`"$env:USER_ID`",`"question`":`"$env:QUESTION`"}"
```

Expected: `200` và response có `answer`.

### Rate Limiting

```powershell
1..15 | ForEach-Object {
  curl -X POST "$env:PUBLIC_URL/ask" `
    -H "X-API-Key: $env:AGENT_API_KEY" `
    -H "Content-Type: application/json" `
    -d "{`"user_id`":`"$env:USER_ID`",`"question`":`"$env:QUESTION`"}"
}
```

Expected: sau khi vượt `RATE_LIMIT_PER_MINUTE`, API trả về `429`.

## Screenshots

- Deployment dashboard: `screenshots/deployment-dashboard.png`
- Service running: `screenshots/service-running.png`
- Test results: `screenshots/test-results.png`
