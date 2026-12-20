# RoboAd Site Scan

Ask your assistant which homepage problems to fix first and how to check your changes. RoboAd reviews a public homepage for technical SEO, generative engine optimization (GEO), answer engine optimization (AEO) and AI crawler access. No account or API key is required.

## Try it

- “Scan the public homepage of roboad.ai. Show the evidence for the top three fixes and how to verify them.”
- “Use the saved report for roboad.ai. Which search crawlers can reach it? Keep training preferences separate.”
- “Which article could address a gap in the report? Show the reasoning and preview its brief.”

## What the audit covers

A scan checks the homepage and selected discovery files. Available evidence can include indexability, canonical URLs, structured data, sitemap availability, robots rules, Markdown support and agent manifests. Older reports may lack some checks. An unknown result means the check was inconclusive. Scores describe readiness and do not measure traffic, rankings or AI citations. The scan does not crawl every page.

**Use public domains only.** RoboAd processes the website address and public content through retrieval and analysis providers. Reports can be viewed publicly on RoboWrite and eligible reports may be indexed. Keep personal data, credentials, private links and query strings out of requests. See [privacy](https://www.roboad.ai/privacy) or [contact support](https://www.roboad.ai/contact).

## Connect

Use the Streamable HTTP endpoint `https://mcp.roboad.ai/mcp` in a compatible MCP client. The commands below install directly from source. Directory availability is separate.

### Claude Code

```text
/plugin marketplace add RoboAdApp/roboad-plugin
/plugin install roboad@roboad-plugins
```

### Codex

```sh
codex plugin marketplace add RoboAdApp/roboad-plugin
codex plugin add roboad@roboad-plugins
```

### Gemini CLI

```sh
gemini extensions install https://github.com/RoboAdApp/roboad-plugin
```

### Grok Build

```sh
grok plugin install https://github.com/RoboAdApp/roboad-plugin
```

## Tools

- `scan_website` takes a public homepage URL. It returns a completed result or an audit ID to check later.
- `get_site_report` retrieves an existing report by audit ID or domain. Use `include_details` to see expanded recommendations and content opportunities.

If a report identifies a relevant content opportunity, you can preview its brief and outline on RoboWrite without signing in. These tools cannot edit a website, create a draft, start a subscription or publish content.

## Development

Run `python3 scripts/validate_manifests.py` and `python3 -m unittest discover -s tests -v` with Python 3.12 or newer. Run `python3 scripts/smoke_test.py` to check live discovery without starting a scan. Build an OpenAI upload with `python3 scripts/package_openai.py ../roboad.zip`.

[MIT license](LICENSE)
