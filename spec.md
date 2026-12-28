Implement a Rest API and MCP server in Python for test case testcase.md.

The test data can be downloaded over a rest api endpoint /taxi/transfer and /ariplane/transfer.
The rest api also provides endpoints /taxi/schema and /airplane/schema to get table and column comments. 

Additionally two MCP server for taxi transfers and airplance transfers should be implemented.
The MCP servers should use the rest api to answer prompts raised in VSCode.

Don't use any python libraries like DuckDB which require a local wheel build.

Provide instructions how to configure and run the rest api and MCP server in Github codespaces and VSCode.
