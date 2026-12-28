# NSTC Exam Registration - Three-Tier App (DevOps Labs)

DevOps lab work by **Laiba Faiz (FA23-BCS-072)**.

Three tiers, run with Docker Compose:

- **Frontend:** Nginx serving the HTML/JavaScript pages on port 80 (forwards `/api` to the backend)
- **Backend:** Node.js / Express REST API on port 3000
- **Database:** PostgreSQL 16 (internal port 5432)

```bash
docker compose up -d --build      # open http://<server-ip>/
```

- `tests/` - Selenium tests (headless Chrome + pytest)
- `Jenkinsfile` - pipeline: Checkout, Build Images, Deploy, Wait for App, Selenium Tests
- `terraform/` - Terraform files used in the Terraform lab
