# Week 5 – CI/CD Pipeline and Self-Hosted LLM Chat

## Project Overview

A self-hosted AI chat application running on Ubuntu Server.

The application uses Flask, Ollama, MariaDB, Nginx, Gunicorn and GitHub Actions.

## Application URL

http://193.166.24.7/viikko5/

## Technologies

- Ubuntu Server
- Python 3.12
- Flask and Gunicorn
- Ollama with Qwen 2.5 3B
- MariaDB
- Nginx
- Git and GitHub
- GitHub Actions
- Ruff and Pytest
- SSH

## Architecture

1. The browser sends requests to Nginx under `/viikko5/`.
2. Nginx forwards requests to Gunicorn at `127.0.0.1:8001`.
3. Gunicorn runs the Flask application.
4. Flask sends prompts to the local Ollama API.
5. Ollama generates responses using `qwen2.5:3b`.
6. MariaDB stores conversation history.

## Application Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Chat interface |
| `/chat` | POST | Sends a message to the AI |
| `/history` | GET | Retrieves conversation history |
| `/health` | GET | Application health check |

## Database

MariaDB stores chat messages in the `chat_history` table.
The table contains a message ID, session ID, role, message content and creation timestamp.

## Security

- The application runs under a dedicated Linux user named `viikko5`.
- Gunicorn listens only on `127.0.0.1:8001`.
- Database credentials and the Flask secret key are stored outside the Git repository.
- GitHub Actions uses GitHub Secrets for deployment credentials.
- Never commit passwords, `.env` files or private SSH keys to Git.

## CI/CD Pipeline

The GitHub Actions workflow is located in `.github/workflows/tests.yml`.

### Continuous Integration

On pushes to `main` and pull requests, GitHub Actions:

1. Checks out the repository.
2. Sets up Python 3.12.
3. Installs project dependencies.
4. Runs Ruff to check code quality.
5. Runs Pytest to execute automated tests.

### Continuous Deployment

Deployment runs only after successful tests and only for pushes to `main`.

GitHub Actions connects to the Ubuntu server using SSH and runs the deployment script.

### Required GitHub Secrets

- `DEPLOY_SSH_KEY`
- `DEPLOY_KNOWN_HOSTS`
- `DEPLOY_HOST`
- `DEPLOY_USER`

Secret values are stored in GitHub and are not included in the repository.

## Running Tests

Activate the virtual environment:

```bash
source venv/bin/activate
```
