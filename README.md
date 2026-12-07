# Module 14 · Calculation History with FastAPI

This project builds on my Module 13 login and registration system by adding a calculation history for each signed-in user. Users can browse, read, edit, add, and delete their own calculations. FastAPI gets the user's ID from the login token, and PostgreSQL stores each calculation with its owner, operands, operation, and result.

[Docker Hub repository](https://hub.docker.com/r/keanek98/module14_is601) · [GitHub Actions runs](https://github.com/kak67-netizen/module14_is601/actions)

## Run the application locally

Start Docker and open an Ubuntu or WSL terminal in the repository root. The web application uses port `8000`, and PostgreSQL uses port `5432`.

On first setup, generate a local JWT signing key. If the project already has a working `JWT_SECRET_KEY` in `.env`, skip this command.

```bash
(umask 077 && printf '\nJWT_SECRET_KEY=%s\n' "$(openssl rand -hex 32)" >> .env)
```

Start the database, build the web image, create the tables, and start the application:

```bash
docker compose up -d --wait db
docker compose run --rm --build web python -c "from app.database import engine; from app.models.calculation import Calculation; Calculation.metadata.create_all(bind=engine)"
docker compose up -d web
```

1. Open [Register](http://localhost:8000/register) and create an account.
2. Open [Sign in](http://localhost:8000/login), enter the same email and password, and click **View my calculations**.
3. Enter two numbers, choose an operation, and click **Add calculation**. The result appears under **Saved calculations**.
4. Click **View** to see a record's ID and details. Use **Edit** to change the numbers or operation, or **Delete** to remove the selected record after confirmation.

## Calculation endpoints

The browser sends the user's JWT with each calculation request. Add and Edit accept numeric fields `a` and `b` and an operation type of `Add`, `Sub`, `Multiply`, or `Divide`. For example, `{"a": 8, "b": 2, "type": "Multiply"}` produces `16`. Division by zero is rejected.

| Operation | Endpoint | Behavior |
| --- | --- | --- |
| Browse | `GET /calculations` | Lists the signed-in user's calculations |
| Read | `GET /calculations/{id}` | Retrieves one calculation by ID |
| Edit | `PUT /calculations/{id}` | Updates the calculation and recomputes its result |
| Add | `POST /calculations` | Saves a new calculation and returns its ID and result |
| Delete | `DELETE /calculations/{id}` | Removes the selected calculation and returns HTTP 204 |

[Interactive API documentation](http://localhost:8000/docs)

## Run the tests locally

Leave the web application and database running. From the repository root, set up the test environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium
```

Create the dedicated test database once. Skip this command if `fastapi_test_db` already exists.

```bash
docker compose exec db createdb -U postgres fastapi_test_db
```

Run the unit and integration tests using the test database URL below. The integration fixture drops its tables after the run, so the separate database preserves the calculations saved in the application.

```bash
DATABASE_URL='postgresql://postgres:postgres@localhost:5432/fastapi_test_db' python -m pytest tests/unit tests/integration -v
```

Run all Playwright browser tests against the running application:

```bash
python -m pytest tests/e2e -v
```

My local runs passed 42 unit and integration tests and 10 browser tests. The calculation-history browser tests cover all five BREAD operations, edits that persist after refresh, deletion that preserves another record, division by zero, signed-out access, and a simulated API error.

## GitHub Actions and Docker Hub

The [CI workflow](.github/workflows/ci.yml) runs the unit, integration, and browser tests, builds the Docker image, and scans it with Trivy. A successful push to `main` publishes `keanek98/module14_is601:latest` to Docker Hub.

To download the published image:

```bash
docker pull keanek98/module14_is601:latest
```