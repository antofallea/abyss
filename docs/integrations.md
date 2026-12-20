# Interoperability

## Local MCP client

Use the absolute path of the launcher and case. A typical client configuration
looks like this after replacing the two paths.

```json
{
  "mcpServers": {
    "abyss": {
      "command": "/absolute/path/abyss/run",
      "args": ["mcp", "/absolute/path/abyss/cases/echo.json"]
    }
  }
}
```

The server uses the standard library, serial JSON-RPC on stdio and the
2025-06-18 protocol version. Only a narrow set of tools is implemented.

| Tool | Example arguments |
|---|---|
| describe_case | `{}` |
| explore | `{"question":"archive","observations":{"ping":false},"budget":3}` |
| preview_probe | `{"question":"archive","observations":{},"probe":"ping"}` |

Both simulations construct a fresh case and a temporary journal. The startup
case remains fixed. No tool writes a file or invokes a model. In an environment
with the official MCP Python SDK 1.30 installed, run
`python3 -m integrations.mcp_smoke` from the ABYSS root with the packages
installed or with the sibling paths below.

## RIS → ABYSS → ChronoWeave → NEXUS

The integrations run in two processes with a JSON handoff, so RIS and NEXUS
can have separate Python environments. Both are optional. The three original
projects remain unchanged.

| Dependency | Tested source revision |
|---|---|
| [RIS](https://github.com/antofallea/relational-identity-structure) | 4078bf93acc90901d4b1d422488629c50dd48e11 |
| [ChronoWeave](https://github.com/antofallea/ChronoWeave) | 529387dd67fa20b4ef899845e5b09f7aae8086f5 |
| [NEXUS AI](https://github.com/antofallea/nexus-ai) | d03e5d8bb82d7ee69a29a55fc70054c4819ac502 |

From the ABYSS root, choose the Python interpreter containing each optional
package and its dependencies. The RIS script also accepts a sibling source
checkout on PYTHONPATH with NumPy installed.

```sh
export PYTHONPATH=../rift:../parallax:../strata
PYTHONPATH="$PYTHONPATH:../relational-identity-structure" "$RIS_PYTHON" -m integrations.ris_demo
"$NEXUS_PYTHON" -m integrations.context_demo
"$NEXUS_PYTHON" -m unittest integrations.test_recall
"$NEXUS_PYTHON" -m integrations.mcp_smoke
```

1. The [RIS run](../integrations/ris_result.json) creates two synthetic vehicle
   records sharing two relations with automatic merging disabled. The signature
   cosine is 1.0. In the supplied case a simultaneous sighting at distinct
   locations rules out one vehicle. No RIS aliases are created.
2. The second program reads that recorded JSON input. It reconstructs the
   candidate, records the simulated sighting in STRATA, checks RIFT's answer
   and requests the PARALLAX plan. To change the input, regenerate
   `integrations/ris_result.json` with the first program.
3. ChronoWeave builds a temporary index over active measurements and retrieves
   evidence at a fixed offset of 60 seconds from the recording. Only explicit
   Boolean observations constrain RIFT.
4. NEXUS plans a local explanation using its built-in demo policy and retrieved
   excerpts. The [trace](../integrations/context_result.json) reports projected
   resource use. Zero model calls were executed. The script also checks that
   a zero-dollar ceiling rejects this route.

These are API integration tests with synthetic observations. Source labels
are supplied by callers. The workflow never treats a ranking score as an
identity decision or as independent verification.
