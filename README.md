# silkrein.com

Source for [www.silkrein.com](https://www.silkrein.com), the website for
[SilkRein](https://github.com/gchen19/SilkRein). It's a Jekyll site that GitHub
Pages builds and serves, set up like
[ankusdrive.com](https://github.com/gchen19/ankusdrive.com).

## Change something

Edit on github.com or in an editor and push to `main`. The site rebuilds in a
minute or two.

| To change | Edit |
|---|---|
| Page text | `index.html` |
| A blog post | One Markdown file in `_posts/`, named `YYYY-MM-DD-short-name.md`; copy the top block of an existing post. Pictures go in `assets/blog/` |
| The blog's list of posts | `blog/index.html` (it fills itself from `_posts/`) |
| The recordings and their numbers | `_data/demos.yml`, with the video and poster in `assets/demos/` |
| The list of tools | `_data/capabilities.yml` |
| What each tool profile is for | `_data/profiles.yml` |
| Colours and layout | `assets/site.css` |
| The logo | `assets/silkrein-logo-light.svg` and `-dark.svg`, copied unchanged from `logo/svg/` in the SilkRein repo |

The recordings come from `docs/demos/` in the SilkRein repo. When one is recorded
again there, copy its `.mp4` and poster here and check the numbers against its
README caption. Keep each recording's "Not covered" line next to its numbers.

## What updates by itself

Every build reads the latest SilkRein release into `_data/release.json`
(`scripts/release_facts.py`):

| On the page | Comes from |
|---|---|
| Version, date, release link, extension file name | The GitHub release |
| "New in vX.Y.Z" | The first paragraph of the release notes |
| Number of tools, and of tools per profile | `evals/tool_groups.json` at the release's tag |
| Tools the desktop extension starts with | `mcpb/manifest.json` at the tag |
| Oldest Python, and the word "alpha" | `packages/silkrein/pyproject.toml` at the tag |
| The MCP Registry card | Shown only while the registry lists SilkRein |

`.github/workflows/pages.yml` checks for a new release every hour and rebuilds
once a day. It warns when the page names a tool that the release doesn't have.
GitHub pauses scheduled runs after 60 days with no activity in a repo; running
the workflow by hand turns them back on.

## Preview locally

```sh
gem install jekyll -v 3.10.0 && gem install kramdown-parser-gfm jekyll-feed jekyll-sitemap webrick
jekyll serve
```

## Hosting

- Repo settings, Pages: source **GitHub Actions**, custom domain
  `www.silkrein.com`, **Enforce HTTPS**.
- DNS: `www` is a CNAME to `gchen19.github.io`; the bare `silkrein.com` has A
  records to 185.199.108.153, 185.199.109.153, 185.199.110.153 and
  185.199.111.153. GitHub Pages forwards it to `www`.
- Search: `robots.txt` and `/sitemap.xml` are built in. Add the domain in Google
  Search Console and Bing Webmaster Tools once, and submit the sitemap.
