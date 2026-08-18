# Push this folder to GitHub

This directory is already a Git repository. The initial commit lives on
the `main` branch. You only need to create an empty GitHub repo and
point this folder at it.

## 1. Create an empty repository on GitHub

Open <https://github.com/new> and create a repository.

Suggested name: `who-life-expectancy-r-analysis`

**Important:** do **not** tick “Add a README”, “Add .gitignore”, or
“Choose a license”. Those files are already here. Adding them on GitHub
creates a conflicting first commit and you will have to pull/rebase
before you can push.

Leave the repo public or private — either works.

## 2. Connect and push

Copy the HTTPS or SSH URL GitHub shows you, then run these three
commands from **this folder**:

```bash
git remote add origin https://github.com/YOUR_USERNAME/who-life-expectancy-r-analysis.git
git branch -M main
git push -u origin main
```

SSH variant:

```bash
git remote add origin git@github.com:YOUR_USERNAME/who-life-expectancy-r-analysis.git
git branch -M main
git push -u origin main
```

That is the whole upload. After the push, refresh the GitHub page.

## 3. Optional — put your name on the commit

The starter commit uses a placeholder author. To stamp your identity
before (or after) the first push:

```bash
git config user.name  "Your Name"
git config user.email "you@example.com"
git commit --amend --reset-author --no-edit
git push -u origin main
```

If you already pushed and GitHub rejects the amended commit, use
`git push --force-with-lease` **only** if you are sure nobody else has
cloned the repo yet.

## 4. Using GitHub CLI instead

```bash
gh auth login
gh repo create who-life-expectancy-r-analysis --public --source=. --remote=origin --push
```

`--source=.` uses this folder; `--push` uploads `main` in one step.

## Troubleshooting

| Problem | Fix |
|---|---|
| `remote origin already exists` | `git remote set-url origin <URL>` then `git push -u origin main` |
| `failed to push … fetch first` | The GitHub repo was created **with** a README. Delete that repo and recreate it empty, or `git pull origin main --allow-unrelated-histories` then push. |
| Authentication prompt | Use a [personal access token](https://github.com/settings/tokens) as the password for HTTPS, or set up SSH keys. |
| File too large | Nothing in this repo is near GitHub’s 100 MB file limit. |
