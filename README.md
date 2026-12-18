# v_Where

[![Tests](https://github.com/JBoogieman/v-where/actions/workflows/tests.yml/badge.svg)](https://github.com/JBoogieman/v-where/actions/workflows/tests.yml)

**Where is that data in ConfigMgr?** Search Microsoft Configuration Manager's SQL views in plain words, pick the columns you need, and get a working query or a ConfigMgr-ready SSRS report. No SQL required.

**[Open v_Where](https://jboogieman.github.io/v-where/)** · [User guide](docs/user-guide.md) · [Executive summary](docs/executive-summary.md) · [Roadmap](https://github.com/JBoogieman/v-where/milestones)

![Report draft: columns from three views, lined up by device for you, with filters and the download below](docs/screenshot-report-draft.png)

## How it works

1. **Search in plain words:** `ram`, `last boot`, `bitlocker`, `primary user`. Everyday words are translated into ConfigMgr's names, and results list the views (tables) that hold the data, with the matching columns listed first and highlighted.
2. **Click + on the columns you want,** from as many views as you need.
3. **Open Report draft.** v_Where connects the views for you (one row per device), explains each connection in plain English, warns you before anything would repeat devices, and gives you the SQL or a ConfigMgr-ready `.rdl` report. Add filters ("model contains Latitude", "last boot more than 30 days ago"), and tick **Ask** to make any of them a question the report asks when it runs.

Got a query already? **Explain SQL** takes any ConfigMgr query, an inherited report's or one from SSMS, and explains every view and column in it, flags what could go wrong, and converts it between the plain version and the SSRS (`fn_rbac_`) version.

**Simple or Expert.** Simple (the default) shows plain names like *Operating System* and *Last Boot Up Time* and only what you need to build a report. Expert adds raw view and column names, data types, `fn_rbac_` functions, Explain SQL and the SQL itself. Switch at the top; your report doesn't change. Light, dark or follow-your-system is one button next to it.

**Hard to break.** Removing a column, a filter or the whole report can be undone. A damaged saved draft loads what it can instead of failing, the site code only takes letters and numbers, and **Start fresh** under **How it works** resets everything (also undoable).

Hover over anything on the page for a short explanation, or open **How it works** for a glossary.

## What it knows

- **841 views, 625 permission-filtered `fn_rbac_` functions and 22,463 columns** from a ConfigMgr current branch lab site (5.00.9152.1000).
- **Which hardware inventory classes and columns aren't collected by default:** the view exists but stays empty until someone turns them on in Client Settings.
- **The Windows (WMI) class behind each inventory view,** and each view's `fn_rbac_` version for SSRS reports.
- **Plain-English descriptions for about 170 of the most-used columns,** like "Installed memory, in KB" under `TotalPhysicalMemory0`.

## What it touches

Nothing in your environment. v_Where is a static web page: it searches a file of view and column names, with no device or user data in it, and never connects to a ConfigMgr database. The SQL and reports it writes only read data, and only when someone runs them.

## Run it yourself

| To | Do this |
| --- | --- |
| Use it offline | `python3 tools/build_offline.py` builds `dist/v_where.html` (about 1 MB). Copy it anywhere and double-click it. |
| Use your own site's schema | Run `extractor/Export-VWhereSchema.sql` with sqlcmd (works where PowerShell is locked down) or `extractor/Export-VWhereSchema.ps1` against your site database, then build the offline copy with `--schema`. See the [user guide](docs/user-guide.md#5-use-your-own-sites-schema). |
| Develop locally | From the repo root, `python3 -m http.server 8000`, then browse to `http://localhost:8000/web/`. |
| Run the tests | `node tools/test_search.js`, `node tools/test_joinplan.js`, `node tools/test_rdl.js`, `node tools/test_sqlexplain.js` and `python3 tools/test_schema_tools.py`. They also run on every push and pull request. |

## Docs

| Doc | For |
| --- | --- |
| [User guide](docs/user-guide.md) | Finding data, building a report, putting it in ConfigMgr, using your own schema |
| [Executive summary](docs/executive-summary.md) | What it is, how it's built, where it stands |
| [How the connections work](docs/how-connections-work.md) | What happens when you add columns from several views |
| [Lab build](docs/lab-build.md) | The Proxmox lab the bundled schema comes from |
| [Contributing](CONTRIBUTING.md) | Reporting a search miss or a bug, running the tests, sending a change |
| [Changelog](CHANGELOG.md) | What changed in each version |

## Project layout

| Path | What's there |
| --- | --- |
| `web/` | The page (`index.html`), search (`search.js`), column descriptions (`columns.js`), the join planner (`joinplan.js`), the .rdl builder (`rdl.js`) and the query explainer (`sqlexplain.js`) |
| `data/schema.json` | Schema export from the lab site |
| `extractor/` | The schema exporter: T-SQL for sqlcmd, or PowerShell |
| `tools/` | Offline build script and tests |
| `lab/` | Scripts and config used to build the lab |
| `docs/` | Documentation |

## Status

Version 1.0.0: see the [changelog](CHANGELOG.md). Planned work is tracked as [milestones](https://github.com/JBoogieman/v-where/milestones) and [issues](https://github.com/JBoogieman/v-where/issues).

## Data policy

All schema data comes from a lab ConfigMgr site built for this project. No production data, hostnames or organization details belong in this repo.

## Acknowledgment

Every project begins with a thought. AI was used to help bring this vision to life.

## License

[MIT](LICENSE). v_Where is an independent project and is not affiliated with or endorsed by Microsoft.
