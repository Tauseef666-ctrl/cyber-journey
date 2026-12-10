# Git cheatsheet

## Daily flow

```bash
git status
git add path/to/file
git commit -m "Meaningful message"
git push
```

## Inspect

```bash
git log --oneline -5
git diff
git diff --staged
```

## Branches

```bash
git switch -c feature/my-change
git switch main
git merge feature/my-change
```

## Safety

- Never commit secrets, tokens, private keys, or real credentials.
- Check `git status` before and after commits.
- Use `.gitignore` for generated/local files.

## Good commit messages

- `Add Module 02 lesson and lab`
- `Fix sitemap and robots metadata`
- `Update progress tracker styles`
