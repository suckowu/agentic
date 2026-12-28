# Transfer REST API and MCP servers

A Python service that exposes taxi and airplane transfer data from CSV files through FastAPI. DuckDB reads the files and loads the `httpfs` extension for HTTP-capable data access. Two MCP servers use the REST API, so VS Code prompts receive data through the same API path.

## REST API

Run the API from the repository root:

```bash
python api.py
```

The API listens on `http://127.0.0.1:8000` and provides:

- `GET /taxi/transfer` - taxi transfer records
- `GET /airplane/transfer` - airplane transfer records
- `GET /ariplane/transfer` - compatibility alias for the test-case spelling
- `GET /taxi/schema` - taxi table and column comments
- `GET /airplane/schema` - airplane table and column comments
- `GET /health` - service status

Open `http://127.0.0.1:8000/docs` for the generated OpenAPI UI.

## GitHub Codespaces

1. Create a Codespace from this repository. The included `.devcontainer/devcontainer.json` creates `.venv` and installs `requirements.txt`.
2. In a Codespaces terminal, start the API:

   ```bash
   .venv/bin/python api.py
   ```

3. The `8000` port is forwarded by the dev container. Keep the API terminal running.
4. Open `.vscode/mcp.json` in VS Code. Start `taxi-transfers` and `airplane-transfers` from the MCP server list, or open the MCP command palette and select **List Servers**.
5. Ask Copilot Chat questions such as "Which taxi transfer has the longest transfer time?" or "What does the airplane transfer table describe?".

The MCP servers use `http://127.0.0.1:8000` inside the Codespace. No API key or external database is needed.

## VS Code on a local machine

1. From the repository root, create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

2. Start the API in one terminal:

   ```bash
   python api.py
   ```

3. Open the repository in VS Code and ensure the workspace trust prompt is accepted.
4. Open `.vscode/mcp.json` and start both MCP servers. VS Code will run `.venv/bin/python mcp_server.py taxi` and `.venv/bin/python mcp_server.py airplane`.
5. Use Copilot Chat with MCP tools enabled and ask a transfer question.

For manual MCP testing, run one server in a terminal while the API is running:

```bash
.venv/bin/python mcp_server.py taxi
.venv/bin/python mcp_server.py airplane
```

The server communicates over MCP stdio, so it is normally launched by VS Code rather than entered interactively.

## Configuration

Set `TRANSFER_API_URL` in the MCP server environment to use a different REST API URL. The default is `http://127.0.0.1:8000`.

The API loads `httpfs` at startup. If the extension is not already installed, DuckDB installs it from its extension repository before loading it.

## Test Rest Api
Ports forward -> 800

https://zany-palm-tree-w9xj6j7rqwr394j4-8000.app.github.dev/health
