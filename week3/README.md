# Week 3 — Open Library MCP server

**Student** Nguyễn Thành Công

This local MCP server searches the Open Library catalog and retrieves work metadata. It uses STDIO and read-only HTTPS requests. The demo needs Python and an internet connection. It runs without a model subscription or an Open Library API key.

## Windows setup

From the repository root, install the dependencies in an isolated environment. The environment is already installed on the course machine.

~~~powershell
Set-Location D:\Stanford\cs146s
python -m venv week3\.venv
.\week3\.venv\Scripts\python.exe -m pip install -r week3\requirements.txt
~~~

The demo starts the server, discovers its tools, searches for a title and looks up the first matching work.

~~~powershell
.\week3\.venv\Scripts\python.exe -B week3\demo.py "the hobbit"
~~~

An MCP client can launch `week3/server/main.py` directly. The server then waits for MCP messages on standard input.

## Verified Windows run

On this machine Windows Application Control blocked native modules in the Conda-based interpreter. The demo passed on 4 December 2026 with the standalone Python 3.12 on drive D. A separate runtime loads the dependencies already installed under `week3/.venv` with Python's normal site initialization.

~~~powershell
Set-Location D:\Stanford\cs146s
$demoPython = 'D:\Codex\2026-12-03\https-themodernsoftware-dev-fall2025-zarsrc-30\work\week3-demo-runtime\Scripts\python.exe'
$env:PYTHONUTF8 = '1'
& $demoPython -B week3\demo.py 'the hobbit'
~~~

Both MCP tools were listed. The search returned `OL27482W`, and the detail request returned The Hobbit and its subjects. The process exited with code 0. To use this Windows runtime with an MCP client, set its server command to the same Python executable and keep the same `server/main.py` argument.

## Claude Desktop example

On Windows, merge this server entry into `mcpServers` in `%APPDATA%\Claude\claude_desktop_config.json`. Adjust paths if needed, restart Claude Desktop and confirm that both tools are listed.

~~~json
{
  "mcpServers": {
    "open-library": {
      "command": "D:\\Stanford\\cs146s\\week3\\.venv\\Scripts\\python.exe",
      "args": ["-B", "D:\\Stanford\\cs146s\\week3\\server\\main.py"]
    }
  }
}
~~~

Ask “Find The Hobbit in Open Library and show the subjects listed for the first matching work.” The client can call `search_books` and pass its `work_id` to `get_book_details`. Approve the calls if prompted. [Official MCP client setup](https://modelcontextprotocol.io/quickstart/server)

## Tool reference

| Tool | Parameters | Result |
| --- | --- | --- |
| `search_books` | `query` between 1 and 120 characters, `limit` from 1 to 10 with default 5 | Total and a ranked list of work IDs, titles, authors and publication years. No matches return an empty list. |
| `get_book_details` | `work_id` such as `OL27482W` | Title, catalog publication date, optional description excerpt, up to eight subjects and a catalog link. |

Example search input and a recorded result

~~~json
{"query":"the hobbit","limit":1}
{"total":464,"books":[{"work_id":"OL27482W","title":"The Hobbit","authors":["J.R.R. Tolkien"],"first_publish_year":1937}]}
~~~

Example detail input and selected fields from the recorded response

~~~json
{"work_id":"OL27482W"}
{"work_id":"OL27482W","title":"The Hobbit","url":"https://openlibrary.org/works/OL27482W"}
~~~

Catalog records can change. The publication year in search and the publication date in the detailed record come from separate fields and may differ.

## Upstream API and failures

- Search uses `GET /search.json` with explicit query, field and limit parameters. [Open Library Search API](https://openlibrary.org/dev/docs/api/search)
- Work lookup uses `GET /works/{work_id}.json`. [Open Library API docs](https://openlibrary.org/developers/api)
- The server retries a transport failure once. Upstream HTTP errors and invalid payloads are reported to the client. HTTP 429 includes a numeric `Retry-After` value when available. Diagnostic logs go to stderr.
- For regular API use, set `OPEN_LIBRARY_USER_AGENT` to an application name and your own contact address. Set it in PowerShell before starting the demo or in the `env` object for the Claude Desktop server entry. With the default User-Agent, leave at least one second between requests. The demo inserts this pause. [Open Library rate limits](https://openlibrary.org/developers/api)
