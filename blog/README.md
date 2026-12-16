# The blog

Live at https://dr.bryankek.my. Pushing to `master` publishes it.

This repository is public: keep unfinished drafts out of it, on every branch.

1. Put one folder per article in `blog/posts/`. The layout is explained at the top of `build.py`.
2. Run `python3 blog/build.py`. It writes `index.html`, `bm/`, `writing/`, `tulisan/`, `art/`, `feed.xml` and `sitemap.xml`. Never edit those by hand.
3. Commit and push.

Articles in other outlets are listed in `published.json`. The look is in `site.css`. `cards.py` draws a share picture for every page (needs `pip install pillow`).
The 2026 campaign pages are gone. `/en/`, `/cn/`, `/ms/` and `/jadual/` only forward to the blog. The media kit still uses `styles.css`, `content/` and `mediakit.md`.

The home page is a feed: the newest article is open, and older ones open in full as the reader scrolls. Projects, about and contact follow it on the same page; `/about/` only forwards there.

The blog is in English only. `/bm/` and `/tulisan/` only forward old Malay addresses to the English pages.
