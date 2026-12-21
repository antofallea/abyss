# ABYSS

<p align="left">
  <a href="https://github.com/antofallea/abyss/actions/workflows/checks.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/antofallea/abyss/checks.yml?style=for-the-badge&label=CI&logo=githubactions" alt="CI" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/Core_Deps-Zero_(Stdlib)-00c835?style=for-the-badge" alt="Zero Core Dependencies" />
  <img src="https://img.shields.io/badge/MCP-Stdio_Server-7c3aed?style=for-the-badge" alt="MCP Server" />
  <a href="demo/index.html">
    <img src="https://img.shields.io/badge/Offline_Viewer-Standalone_HTML-0284c7?style=for-the-badge&logo=html5&logoColor=white" alt="Offline HTML Viewer" />
  </a>
  <img src="https://img.shields.io/badge/Stack-RIFT_%C2%B7_PARALLAX_%C2%B7_STRATA-0ea5e9?style=for-the-badge" alt="RIFT · PARALLAX · STRATA Stack" />
</p>

**Find the smallest disagreement between two possible answers. Then find out what it would cost to settle the question.**

ABYSS is an offline decision workbench for finite Boolean models. Inspect
alternative explanations, run measurements in a simulation and replay a decision
from its observation history. The supplied missions and UI are in Italian.

[Guida in italiano](docs/italiano.md) · [Experiments](docs/experiments.md) · [Integration guide](docs/integrations.md)

## First dive

Open the downloaded [demo/index.html](demo/index.html) in a browser. It contains
the entire viewer and three cases. No server, credentials or model download.
In **Eco abissale**, choose **No** on the first suggested test and **Sì** on the
second. Both remaining worlds agree that the sender has an intact archive.
They disagree about the current, which does not affect the answer.

The CLI expects sibling checkouts named `rift`, `parallax`, `strata` and `abyss`.
From the `abyss` directory, with Python 3.11+:

```sh
./run ask cases/echo.json archive --tree
./run replay cases/echo.json demo/scenario.json
./verify
```

The four core packages use only the Python standard library at runtime. To
install them from source in your preferred virtual environment, run
`python3 -m pip install ../rift ../parallax ../strata .`. The console command
`abyss` then accepts the same arguments as `./run`. To install the supplied
wheels from the extracted archive use `python3 -m pip install --no-index ../wheels/*.whl`.

## Four independent repositories

| Package | Responsibility |
|---|---|
| RIFT · `rift-worlds` | Compile possible worlds, count them, and find minimal changes or an irreducible explanation |
| PARALLAX · `parallax-probes` | Minimize worst-case measurement cost or return an indistinguishable pair |
| STRATA · `strata-observations` | Keep SQLite histories, retract evidence, fork and compare revisions |
| ABYSS · `abyss-workbench` | Combine case files, explanations, budgets, CLI, MCP, and the offline viewer |

RIS, ChronoWeave and NEXUS are optional adapters. The [six-component example](integrations/context_result.json)
starts from two similar vehicle records and ends with a local route estimate.
The reasoning step uses the case's explicit constraints. A similarity score or
language model output cannot override those constraints.

## Reversible investigations

Use a fresh SQLite filename for this example. The revision changes after each
write. Supply the last revision you saw to guard against stale updates.

```sh
./run --db dive.sqlite observe cases/echo.json ping no --source sonar --expected 0
./run --db dive.sqlite fork cases/echo.json alternate 1
./run --db dive.sqlite observe cases/echo.json disk_n yes --source decoder --expected 1
./run --db dive.sqlite --branch alternate observe cases/echo.json disk_n no --source simulator --expected 1
./run --db dive.sqlite diff cases/echo.json archive 2 3
./run --db dive.sqlite --branch alternate retract cases/echo.json 3 --source review --expected 3
./run --db dive.sqlite ask cases/echo.json archive --at 2
```

A retraction removes the logical effect of an observation. Historical cost
remains charged in the journal. Editing a hypothetical scenario in the viewer
recomputes the price of its current readings only. Exported JSON captures that
scenario. Replay runs in a new in-memory journal.

## Bring your own case

Copy [cases/echo.json](cases/echo.json). Declare ordered atom names, named
rules, questions, priced probes and an integer budget. Use expressions of the
form `{"one":["iris","nox"]}` or `{"not":"iris"}`. The full operator set is
`all`, `any`, `one`, `not`, `implies`, `iff`, `xor`. A named rule must hold in
every world. Each probe measures the truth of its expression. Text labels are
optional. The case fingerprint binds a saved scenario to its input, including
labels and costs.

With the packages installed:

```sh
python3 -m abyss.export cases/echo.json --out my-case.html
abyss mcp cases/echo.json
```

The MCP server exposes `describe_case`, `explore` and `preview_probe` over
stdio. A client cannot switch files or persist hypothetical observations.
[Setup and reproduction](docs/integrations.md) include a real SDK smoke test.

## Scope

This is research software for small trusted inputs. Results are conditional
on the declared rules, deterministic observations and fixed synthetic costs.
Counts are not calibrated probabilities. There is no physical sensor control.

The offline viewer precomputes all states, up to 8 atoms, 5 probes and
8 questions per case. The symbolic engine accepts up to 160 atoms and the
planner up to 12 probes, subject to resource limits. Hard instances can be
exponential. The planner reports failure when exact search exceeds its limits.

`./build-demo` regenerates the bundled page. `./verify` runs all four local
test suites, compares deterministic reports and checks the viewer scripts
when Node.js 22 is installed. The CI definition pins the sibling Git revisions
and assumes those repositories exist under the same owner.

To package local sources, use `python3 scripts/package.py` from four clean
main checkouts with pip, setuptools 68+ and wheel support. The archive in
`dist/` contains committed files, full main-branch Git bundles and four wheels.
See the [archive guide](docs/start.md) for restoration commands.
