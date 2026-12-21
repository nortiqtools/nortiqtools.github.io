# NortiQ Tools

Small digital files for money, time and the home: Excel and Google Sheets templates, planners, PDFs and AI prompt packs. Pay once, download it on the spot, no account.

- Store: https://nortiqtools.github.io/
- All products: https://nortiqtools.github.io/products/
- What the store is: https://nortiqtools.github.io/store/

## Adding a page

The sitemap is generated, never edited by hand:

    python3 scripts/gen_sitemap.py

Add the page directory (with its `index.html`) and, for a product, its card in
`products/index.html`. Then run the command above and commit the `sitemap.xml`
it writes.

The script lists every catalogue card plus every page that is not marked
noindex, keeps existing entries in their current order, and appends new ones
alphabetically. It checks its own output: if the number of catalogue cards and
the number of their sitemap entries differ, it writes nothing and exits
non-zero, so a short sitemap cannot ship by accident.
