# THE BLUE HOUR / V3.0 — Autonomous Publishing

Single-page digital magazine with ten columns, including Field Notes (HSE), and a cloud-ready daily publishing pipeline. The bundled editions are samples from November 24–25, 2026. No account, API key or live deployment is included. V3 uses GitHub Actions + GitHub Pages rather than a paid application server, and stores editions in a version-controlled JSON archive. SQLite is a local working cache rebuilt from that archive on fresh runners.

## 1. Preview on your computer

Extract the ZIP, open `the-blue-hour-v3` in VS Code and install Python 3.10+ if needed (https://www.python.org/downloads/). Open a terminal:

```powershell
py serve.py
```

Visit http://localhost:8000. You can also open `public/index.html` or the standalone preview directly. The local server serves only `public/`, not credentials or the database. Mac/Linux: substitute `python3` for `py`.

## 2. Create your online site (no API spending yet)

1. Review the project contents before upload. **GitHub Pages is public by default, even when a private source repository is used unless your plan supports private Pages access.** GitHub Free supports Pages from public repositories. The public site contains your editions, playlist-related references, astrology and HSE interests. A public repository also exposes `editorial.txt`, source code and archive. Remove personal details or choose a private hosting alternative if you do not want that. Do not upload employer-confidential information.
2. Create a GitHub repository called `the-blue-hour` at https://github.com/new. Choose visibility knowingly. GitHub Desktop (https://desktop.github.com/) is the easiest way to publish the extracted project folder; add the folder as a local repository, commit, and publish. Ensure `.github/workflows/publish.yml` is included. Alternatively use Git CLI. Never commit `.env`, credentials or SQLite files. **Do not upload a ZIP as a single file**; upload the contents of the project folder to the repository root.
3. On GitHub, open Settings → Pages → Build and deployment → Source → GitHub Actions. If a template is offered, do not add a second workflow; the project includes one.
4. In the Actions tab select **The Blue Hour / Publish** → Run workflow → `deploy_existing` → Run workflow. Use the default branch (typically `main`). This deploys the existing archive and makes no API calls. If your organization blocks write tokens or Pages, a repository admin must permit the workflow and its deployment environment. The included workflow requests the permissions it needs.
5. When successful, find the actual site URL in Settings → Pages or the deployment job. It is normally `https://YOUR-USERNAME.github.io/the-blue-hour/`. This example is not a live URL. Bookmark the real address on your phone.

## 3. Connect AI publishing

Create a project API key at https://platform.openai.com/api-keys and configure separate API billing. ChatGPT Plus does not cover API charges. Set a usage budget/alerts in the API dashboard; alerts are not necessarily a hard spending cap. Never share the key in chat or place it in public JavaScript.

In your repository: Settings → Secrets and variables → Actions → Secrets → New repository secret:

- Name: `OPENAI_API_KEY`
- Value: your own API key

Under the Variables tab, optionally add `OPENAI_MODEL` with value `gpt-5.4-mini` (the default; confirm access in your API project). The publisher makes a research request with web search and a structured editorial request. Research is limited to 20 hosted tool calls per request; model/output limits also apply. This bounds a single attempt, not a guaranteed dollar cost.

To generate now, run the same Actions workflow with `generate_today`. It will skip a date already present, with no API call, including dates covered by the sample editions. Once the generation succeeds, the archive is committed and the site redeployed. Check the run log and confirm the issue date and sources. A failed validation does not deploy a replacement.

## 4. Switch on daily publishing

In repository Settings → Secrets and variables → Actions → Variables, create a repository variable `ENABLE_DAILY_PUBLISH` with the exact value `true`.

- Primary run: 7:40 a.m. America/Anchorage, every day (aiming for an edition around 8 a.m.).
- Recovery run: 8:40 a.m. America/Anchorage. If today's edition is already archived, it skips AI generation and republishes the archive, which also recovers a failed deployment.
- Both schedules use IANA timezone support, including Alaska daylight saving time. GitHub can delay or drop scheduled runs; 8 a.m. is a target, not a delivery guarantee. A failed primary generation may incur a second API charge when recovery attempts generation. No unlimited retry loop.
- GitHub serializes publishing runs and uses a non-force Git push. If the branch changed or protection prevents committing, the run fails instead of overwriting it. Manual runs remain available. GitHub may disable schedules on inactive public repositories; check the Actions tab if updates stop.
- To pause daily generation, change the variable to `false` or disable the workflow in Actions. Manual `deploy_existing` is always no-cost from the API perspective.

## 5. Publishing safety and recovery

The UI shows the date of the most recent stored edition and explicitly labels it if today's issue is not yet available. Refresh to load new content. Your existing issue remains readable when generation fails. The workflow validates the archive, source URLs, HSE source hostnames, section structure, asset paths, and browser export before committing and uploading `public/`. Demo editions are rejected in cloud deployment. The archive is committed before Pages deployment; if Pages fails, run `deploy_existing` again without spending on AI.

Sources are linked, not independently fact-checked by software. Verify generated facts, astrology dates and HSE regulatory references before using them; never treat generated content as jobsite-approved procedures. The engine reviews 14 recent non-demo issues for repetitive topics, but cannot guarantee zero repetition. Initial sample editions are historical examples, not live verified reporting.

Local testing (optional):

```powershell
py -m unittest -v tests cloud_tests
py publish.py --demo --date 2099-01-01
py remove_demo.py 2099-01-01
```

Do not commit demo archive changes. For local paid generation copy `.env.example` to `.env`, set your key privately and run `py -m pip install tzdata` if timezone support is missing on Windows. Run `py publish.py`; use `--replace` only when deliberately replacing an existing edition, preferably with a backup. For cloud runs the date is determined in Alaska. Before developing locally on another machine, pull the current Git archive; if local SQLite is stale, delete `data/editions.sqlite3` (only after ensuring the JSON archive contains everything you need) and run `py publish.py --export` to rebuild it. To restore an older published archive, revert the desired archive commit (both JSON and JS) in Git and run `deploy_existing`. Back up the repo.

## 6. Files

- `.github/workflows/publish.yml` — cloud scheduling, manual publishing, archive commit and Pages deployment.
- `data/archive.json` — durable canonical archive in Git; keep it with `public/editions.js`.
- `data/seed.json` — original sample editions.
- `publish.py` — Responses API research and writing, validation, SQLite cache, atomic file exports.
- `cloud_check.py`, `cloud_tests.py`, `tests.py` — validation and offline regression tests.
- `public/` — single-page site, illustrations, all interactive features and latest-edition banner.
- `editorial.txt` — editable editorial brief.
- `.env.example` — template for local development only; never add an actual key to this file.

## 7. What's not connected yet

No live OpenAI API call or actual GitHub deployment has been performed in this build. GitHub setup, credentials, billing and enabling daily publishing are your actions. Bookmarks/challenges remain in browser storage, not synced between devices. Website push notifications and accounts are planned for later phases. The existing ChatGPT morning briefing is separate; this website independently generates editions, and does not post the exact ChatGPT task output. No change was made to that scheduled task.

Official references: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages ; https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onschedule ; https://developers.openai.com/api/docs/models/gpt-5.4-mini ; https://developers.openai.com/api/docs/guides/tools-web-search ; https://platform.openai.com/pricing
