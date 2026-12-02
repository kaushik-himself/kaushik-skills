# Agent prerequisites

Check the current executing agent before the first investigation or after moving to another agent.
A local Codex tool connection does not provide tools to Wall-E or another remote session.

## REA checks and installation

Check these states separately:

- The agent advertises readable `reverse-engineer-anything` instructions.
- Its actual MCP tool list includes the REA operations needed for this investigation.
- Its shell can run a compatible REA CLI when MCP is unavailable.

Use installed instructions and connected tools when they already work.
Run an actual REA analysis on a small synthetic artifact and retain its Evidence identity.
A configuration file, `doctor` result, standalone `tools/list`, or successful package install cannot establish an active agent connection.

When instructions are missing or the investigation needs a CLI fallback, run this helper from `src/document_extractor`:

```bash
python -m analysis.crm_inventory.rea_setup --client opencode
```

Use `codex` for Codex, `opencode` for Wall-E, or `claude_code` for Claude Code.
The helper selects that client's normal skill directory.
For another client, pass `--client other --skill-root "$AGENT_SKILL_ROOT"` using its documented absolute skill directory.
Use `--skill-root` for an agent-specific override of a known client's directory too.
Do not infer the client from the CRM or install into another agent's profile.

If the agent advertises existing REA instructions from another filesystem location, pass `--installed-skill "$REA_SKILL_FILE"`.
The helper preserves that file. It also preserves an installed skill found in the selected skill directory.
It copies the complete bundled skill, including references, only when the skill is absent.
Read the returned `skill_path` before continuing. Installation may require rediscovery for automatic skill selection.

The helper probes compatible official npm CLIs at version `6.8.0` or newer before reusing them.
If a candidate lacks the required HAR capability, it preserves that installation and tries another candidate.
Otherwise it installs the official `rea-agents@6.8.0` package once in a private, versioned cache.
If that pinned installation fails its analysis probe, the helper reports failure without repeating installation.
Use `--install-root "$REA_INSTALL_ROOT"` to choose another absolute, dedicated directory outside captured application trees.
The pinned release requires Node.js `^22.23.4 || ^24.22.1 || >=26.12.1`.
Wall-E's previous Node.js `22.23.2` does not satisfy this requirement.
It requires npm for acquisition. It does not upgrade Node.js or install native analysis engines.
An incompatible or missing Node.js runtime remains an explicit setup blocker.

The helper checks a synthetic HAR through the real CLI.
It verifies the returned Evidence identity, operation, source digest, and one-record result.
The output includes `cli_command`, `skill_path`, version information, and private evidence references.
Keep these references in the run state. Use the returned command path for subsequent CLI work.
`mcp_tools: agent_check_required` means the shell helper cannot attest the agent's active MCP tools.
Keep this capability evidence separately from actual CRM source-analysis Evidence in the run manifest.

Continue through the CLI when connected MCP tools are absent and the required CLI operations succeed.
Inspect that release's actual command help before composing requests.
Do not assume repository-main instructions describe every command in an older pinned release.
Retain complete CLI Evidence outside prompts and inspect bounded views.
If the required operation fails, report its concrete blocker and preserve useful partial inventory work.

MCP registration is optional for this capture-and-CLI workflow.
The helper does not change MCP configuration or restart the agent.
If the task specifically requires MCP registration, follow REA's scoped connection-recovery instructions and verify tools after reconnection.

## Other prerequisites

Use the Butler Python environment with Playwright and a private writable artifact directory.
Use the setup handoff's selected organization, scope, and credential reference.
Live capture also needs AWS reads for the Anchor key and identity-grant catalog, an enrolled identity, and approved-host connectivity.
AWS SSO or S3 access does not establish those exact Secrets Manager permissions.

The JavaScript candidate helper needs a trusted Acorn parser.
Use a checkout with installed `node_modules`, or pass an explicit `--parser-module` path.
An isolated worktree can lack normal Acorn resolution even when another checkout has the package.
Keep Acorn extraction evidence separate from actual REA Evidence.
Use captured traffic and targeted REA inspection to establish methods, relationships, and read behavior from static path candidates.
