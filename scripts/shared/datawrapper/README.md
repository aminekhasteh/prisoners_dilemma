# Article tables as Datawrapper embeds

Substack turns a Datawrapper link pasted on its own line into a live table ([Substack's guide](https://support.substack.com/hc/en-us/articles/15722290158100-How-do-I-embed-Datawrapper-charts-in-a-Substack-post)), so every article table is a Datawrapper table. The table itself lives here, as two small committed files, and `dw.py` sends it to Datawrapper.

| File | What it is |
|---|---|
| `data/<article>/tables/<name>.csv` | The cells, header row first |
| `data/<article>/tables/<name>.json` | The spec: title, description, notes, source and the table settings |
| `data/<article>/tables/datawrapper_charts.json` | Written by `dw.py publish`: which Datawrapper table each spec was published to, and its link |
| `scripts/<article>/tables/<name>.py` | Builds the CSV and the spec from the data, so the numbers in the notes cannot drift from the cells |

## Commands

```bash
SPEC=data/article3_newer_llms/tables/which_llms_did_i_ask.json
.venv/bin/python scripts/article3_newer_llms/tables/which_llms_did_i_ask.py   # rebuild the CSV and the spec
.venv/bin/python scripts/shared/datawrapper/dw.py check $SPEC                 # validate, no network
.venv/bin/python scripts/shared/datawrapper/dw.py steps $SPEC                 # the same table as steps for the editor, no network
.venv/bin/python scripts/shared/datawrapper/dw.py publish $SPEC --png plots/article3_newer_llms/which_llms_did_i_ask.png
.venv/bin/python scripts/shared/datawrapper/dw.py pull $SPEC                  # what Datawrapper stores for the table
```

`publish` creates the table the first time and saves its id. Every later run updates that same table and publishes it again, so the link in a post never changes. It ends by printing the link to paste into Substack (`https://www.datawrapper.de/_/<id>/`) and stops with a list if Datawrapper did not keep a setting as sent. Standard library only.

## One-time setup

1. A free Datawrapper account. Building a table works without one, but publishing and PNG export do not.
2. An API token from `app.datawrapper.de/account/api-tokens` with the scopes **Chart: read** and **Chart: write**.
3. The token goes next to the LLM keys in `~/.config/pd-llm/keys.env` (mode 600) as `DATAWRAPPER_API_TOKEN=...`, or into the environment variable of the same name. It is never printed and never belongs in the repo.

The free plan allows 500 creates, 1,000 publishes and 3,000 exports a month through the API.

## Without a token

`dw.py steps SPEC` prints the table as a short list to click through in the Datawrapper editor: upload the CSV, the Refine settings, the Annotate texts, then Publish.

## Table settings

`metadata` in the spec goes to Datawrapper unchanged (`describe`, `annotate`, `visualize`). Datawrapper documents `describe` and `annotate` in its [developer docs](https://www.datawrapper.de/developer/visualization-properties) but not the table options under `visualize`, and recommends setting an option in the editor and reading the chart back. That is `dw.py pull`: change something by hand in the editor, pull, and copy the new keys into the table's build script.

Confirmed on the live API (first publish, 16 Dec 2026): `sortTable`, `sortBy`, `sortDirection`, and per column `format`, `showAsBar` and `style.bold`. For a key not on this list, `publish --png` is the check: look at the PNG, and if the setting did not take, set it in the editor and `pull`.

## Published tables

| Table | Link to paste into Substack |
|---|---|
| Which LLMs did I ask? (`data/article3_newer_llms/tables/which_llms_did_i_ask.json`) | https://www.datawrapper.de/_/ioybb/ |
