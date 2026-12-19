### A. Repository Base and LFS Sources (Independent | Est: 20m)

### Context and Approach

Establish the empty signed root commit on `main`, then land root dotfiles, `LICENSE.md`, Eric Lengyel's Git LFS reference PDFs and C++ tables, the archived `unity-packaging-polish` plan, and this plan inside PR 1 (`create: repository base`) so every tracked file enters `main` exclusively through a verified pull request.

- [x] A1. Verify local toolchain and create signed empty root commit (Independent | Tier: Low | Effort: Low | Est: 5m)
  - Context: Confirms SSH signing (`git@reromanlee.com`), Git LFS, `npm`, and `gh` authentication before mutating refs, and establishes the single empty initial commit on `main` required by GitHub to open pull requests.
  - Scope & Entry: `Scope: repository git state`, `Entry: .git/HEAD`
  - Action: Run `git lfs install --local`, confirm `ssh-add -l`, `npm --version`, and `gh auth status`, then create `git commit --allow-empty -m "create: empty repository"` on `main` (and push `origin main` during remote PR delivery).
  - Verify: `git log -1 --format="%G? %s"` reports `create: empty repository` with a valid SSH signature and `git diff-tree --no-commit-id --name-only -r HEAD` returns `0` files.

- [x] A2. Populate root dotfiles, license, LFS sources, and plans on PR 1 branch (Depends on: A1 | Tier: Low | Effort: Medium | Est: 15m)
  - Context: Lands `.gitattributes` (enabling `*.pdf filter=lfs`) in the very first file-bearing PR so Eric Lengyel's `59.4 MB` PDF enters Git LFS from commit one without ever touching standard Git blob storage.
  - Scope & Entry: `Scope: repository root and Documentation/`, `Entry: .editorconfig`, `.gitattributes`, `.gitignore`, `LICENSE.md`
  - Action: Branch `create/repository-base` from `main`; copy `.editorconfig`, `.gitattributes`, `.gitignore`, `LICENSE.md`, `Documentation/Sources/` (both PDFs plus `TransvoxelDataTables.cpp`), and `Documentation/Plans/unity-packaging-polish/` from `E:\github-reromanlee\TransvoxelOld` alongside `Documentation/Plans/clean-slate-release/`; stage and sign logical commits passing `repository_workflow.py check-commit`.
  - Verify: `git lfs ls-files` lists both `Documentation/Sources/*.pdf` entries, `repository_workflow.py check-branch` exits `0`, and `line_endings.py check .` plus `encode_text.py check .` exit `0`.
