### B. Artwork Migration and Social Brand Assets (Depends on: A1 | Est: 35m)

### Context and Approach

Moves README visual identity out of `.github/` into `Documentation/Assets/` in strict `ProductBrand` and `RepositoryWorkflow` cadence: one `1280x720` `16:9` raster hero cover followed by one borderless `1280x632` `2x 1:1` animated collage strip (`16px` transparent gutter) merged from the two existing `540x540` `15 fps` GIFs, plus a ready-to-upload `1280x640` `2:1` GitHub OpenGraph social card (`<= 1,000,000 B`). Removes the 3 superseded `.github/` artwork files to avoid ~13.5 MB of duplicate media bloat.

- [ ] B1. Render hero cover, 2x GIF collage strip, and GitHub social preview (Depends on: A1 | Tier: Middle | Effort: Medium | Est: 20m)
  - Context: `repository_workflow.py` bans HTML image tables and requires secondary `*-collage*` strips to match the primary `16:9` cover width (`1280px`), while `product_brand.py` enforces `.png`/`.webp`/`.gif` (`1280x720`) on `readme-cover`, `1280x632` on `2x 1:1` collages, and `1280x640 <= 1,000,000 B` on `github-social`.
  - Scope & Entry: `Scope: Documentation/Assets/ and .github/`, `Entry: Documentation/Assets/transvoxel-cover.png`, `Documentation/Assets/transvoxel-collage.gif`, `.github/social-preview.png`
  - Action: Render `.github/transvoxel-cover.jpg` to `Documentation/Assets/transvoxel-cover.png` (`1280x720`) via `product_brand.py render --profile readme-cover`; compose `.github/transvoxel-lods.gif` and `.github/transvoxel-terraforming.gif` into `Documentation/Assets/transvoxel-collage.gif` (`1280x632`, `2x 1:1`, `15 fps`) via `product_brand.py collage --aspect 1:1 --width 1280`; render `.github/transvoxel-cover.jpg` to `.github/social-preview.png` (`1280x640`, falling back to `.github/social-preview.jpg` if lossless PNG exceeds `1,000,000 B`) via `product_brand.py render --profile github-social --preview-thumb <scratch-thumb>`; inspect `320x160` scratch thumbnails via `read_file` for visual clarity and delete scratch previews afterward.
  - Verify: `product_brand.py check --strict Documentation/Assets/transvoxel-cover.png Documentation/Assets/transvoxel-collage.gif .github/social-preview.*` exits `0`, cover is `1280x720`, collage is `1280x632`, and social preview is `1280x640` and `<= 1,000,000 B`.

- [ ] B2. Remove superseded .github artwork files (Depends on: B1 | Tier: Low | Effort: Low | Est: 15m)
  - Context: Keeps `.github/` clean for workflows and the `2:1` OpenGraph social card only, preventing ~13.5 MB of superseded hero/GIF duplicates in git HEAD while retaining them in git history.
  - Scope & Entry: `Scope: .github/`, `Entry: .github/transvoxel-cover.jpg`, `.github/transvoxel-lods.gif`, `.github/transvoxel-terraforming.gif`
  - Action: Run `git rm .github/transvoxel-cover.jpg .github/transvoxel-lods.gif .github/transvoxel-terraforming.gif` after confirming all three replacement assets in `B1` passed `product_brand.py check --strict`.
  - Verify: `git status --short` shows all three old `.github/` media files deleted, `Documentation/Assets/` contains `transvoxel-cover.png` and `transvoxel-collage.gif`, and `product_brand.py check --strict Documentation/Assets/ .github/social-preview.*` exits `0`.
