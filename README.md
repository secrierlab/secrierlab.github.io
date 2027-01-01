# Secrier Lab website

The website at https://secrierlab.github.io. Everything below can be done in the browser. Changes appear within a few minutes of saving.

## Add someone

1. **[Open the new member form](https://github.com/secrierlab/secrierlab.github.io/new/master/_people?filename=firstname-lastname.md&value=---%0Aname%3A%20%22Firstname%20Lastname%22%0Astatus%3A%20current%0Agroup%3A%20phd%0Arole%3A%20%22PhD%20Student%22%0Aaffiliation%3A%20%22%22%0Aemail%3A%20%22someone%40ucl.ac.uk%22%0Apubs_as%3A%20%22Lastname%20F%22%0A---%0AA%20few%20sentences%20about%20the%20person.%0A)**. Replace the example details and name the file after the person, for example `jane-smith.md`. Press "Commit changes".
2. **[Upload their photo](https://github.com/secrierlab/secrierlab.github.io/upload/master/images/people)** with the same name, for example `jane-smith.jpg`. Any size or shape works: it is cropped around the face automatically. Without a photo, the page shows their initials.

`group` sets the order on the page: `pi`, `postdoc`, `phd`, `student` or `visiting`. Within a group, people with an `order` line (`order: 1`, `order: 2`…) come first, then everyone else alphabetically.
`pubs_as` is their name as PubMed writes it. It puts their papers on their profile and their name in bold in the papers list. Separate variants with commas.
Optional lines: `ucl` (the address of their UCL profile), `website`, `scholar`, `orcid`, `github`, `linkedin`, `bluesky` (the full handle, such as `name.bsky.social`), `twitter`.

## When someone leaves

Open their file in [`_people`](https://github.com/secrierlab/secrierlab.github.io/tree/master/_people), press the pencil, and change two lines:

```
status: alumni
now: "postdoc at the University of Cambridge"
```

They move to "Past members", at the top of the list. To place them elsewhere, add for example `order: 5` (and remove any `order` they had as a current member). To remove someone altogether, delete their file.

## Prefer a form?

Sign in at [Pages CMS](https://app.pagescms.org) with GitHub and open this repository. People and news posts can be edited as forms, with photo upload. It is a free outside service that needs permission to edit this repository; `.pages.yml` sets it up.

## Papers

The list updates every Monday from [Europe PMC](https://europepmc.org), which covers PubMed, bioRxiv and medRxiv. A preprint disappears from the list once its published version is there.

- To update now: [Update papers](https://github.com/secrierlab/secrierlab.github.io/actions/workflows/update-papers.yml), then "Run workflow".
- To hide a paper, add one that was missed, or list a brand new one that PubMed does not have yet: edit [`_data/papers_settings.yml`](https://github.com/secrierlab/secrierlab.github.io/edit/master/_data/papers_settings.yml).

## Photos of lab life

[Upload them here](https://github.com/secrierlab/secrierlab.github.io/upload/master/images/gallery). The file name becomes the caption: `2026-07-summer-picnic.jpg` shows as "Summer picnic, 2026". For a caption with an apostrophe or comma, add a line to `_data/gallery_captions.yml`. Newest come first. Capitals are kept, so `2026-05-congratulations-Emma.jpg` works. Location data is removed automatically. The team photo on the home page is `2026-12-team-photo.jpg`: to change it, edit that name in `index.html`.

## Everything else

| To change | Edit |
| --- | --- |
| Home page | `index.html` |
| Research | `projects/index.html` |
| Methods and software | `_data/methods.yml` |
| Funders | `_data/funders.yml` (add official logos to `images/funders/`) |
| Vacancies | `misc/join.md` |
| Lab philosophy | `labphilosophy/index.md` |
| News | add `_posts/2026-01-31-title.md` |
| Menu | `_data/navigation.yml` |
| Colours and type | `assets/site.css` |

To preview on your own computer: `gem install jekyll jekyll-feed jekyll-seo-tag jekyll-sitemap`, then `jekyll serve`.

Fonts: Red Hat Display and Red Hat Text, SIL Open Font License (`assets/fonts/LICENSE.txt`).
