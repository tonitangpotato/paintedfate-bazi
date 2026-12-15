# Release procedure

GitHub installs work without publishing a Python distribution. The manual workflow publishes a numbered version to PyPI, then submits its manifest to the official MCP Registry. Only run it for a reviewed public release.

## First release

In [PyPI publishing settings](https://pypi.org/manage/account/publishing/), add a pending GitHub publisher for this project. For an existing project use its Publishing settings instead.

| Field | Value |
| --- | --- |
| PyPI Project Name | paintedfate-bazi |
| Owner | tonitangpotato |
| Repository name | paintedfate-bazi |
| Workflow name | release.yml |
| Environment name | pypi |

No PyPI API key belongs in the repository. The publishing jobs request short-lived identity via GitHub Actions. The test job has read-only access.

## Each release

1. Review the code, attribution, wheel and source distribution. Update the version in pyproject.toml and both version fields in server.json. Keep the README mcp-name comment.
2. Open [the manual release workflow](https://github.com/tonitangpotato/paintedfate-bazi/actions/workflows/release.yml). Select main and enter the matching version. Leave registry_only unchecked for a new release.
3. Check the distribution on [PyPI](https://pypi.org/project/paintedfate-bazi/) and search [the MCP Registry](https://registry.modelcontextprotocol.io/?q=paintedfate-bazi). If PyPI succeeded and registry submission failed, retry the exact version with registry_only checked.
4. Install the released version in a clean environment and check both the chart calculation and the classics source links.

[PyPI trusted publishing](https://docs.pypi.org/trusted-publishers/adding-a-publisher/) · [Registry package metadata](https://modelcontextprotocol.io/registry/package-types) · [GitHub Actions publishing](https://modelcontextprotocol.io/registry/github-actions)
