# Complete project: run, test and submit

## Download choices

- Bloom-complete.zip: entire source for immediate testing. Unzip; it contains a Bloom folder.
- bloom-complete.bundle: the committed Git branch and complete history. Recommended for bringing this work into your existing Git clone. Do not unzip it.

Branch: shohaani-complete-project. Based on origin/shohaani-charts as fetched on December 11, 2026. Main is unchanged. No push or deployment was performed.

## Run from the ZIP

Unzip Bloom-complete.zip in Downloads, then:

```sh
cd ~/Downloads/Bloom
python3 --version
python3 server.py
```

Requires Python 3.9 or newer. If Python is missing, install Python 3 from python.org and reopen Terminal. No other dependencies are needed.

Open http://127.0.0.1:8000. Choose Create an account and use fake information, for example sample@example.com and a made-up password of at least 10 characters. Your account is actually saved locally; use those same details to log back in. There is no built-in demo account or password reset.

Keep Terminal open. Control+C stops the app. Data persists across restarts in data/tracker.sqlite3. Do not upload that file.

If you see an address-in-use error, stop the other server or run:

```sh
PORT=8001 python3 server.py
```

Then open http://127.0.0.1:8001. Use the same hostname consistently. Do not use python -m http.server or Live Server: they cannot serve the backend.

## Test checklist

1. Register with mismatched passwords: expect a message. Then register successfully.
2. Log out and try an incorrect password; log in with the correct one.
3. Save today's check-in with flow, pain and symptoms. It should take less than a minute; time your own usability test.
4. In Calendar, select today. Verify the flow marker, pain score and symptom list.
5. Select Edit check-in, change pain, save, then return to Calendar and Trends.
6. Add a past-date entry. Reopening the same date edits the existing entry, rather than creating a duplicate.
7. Save a flow-only entry. Its pain must remain “Not recorded”; it must not lower the pain average.
8. In Trends, select All dates. See pain and symptom summaries. Use View sample data to preview full charts without writing records.
9. Try a range with no entries, one pain score, and an end before the start. Confirm helpful messages.
10. Refresh, log out and log back in: records should persist.
11. Create a second test account: it must not see the first account's records.
12. Delete a sample entry with its confirmation. In Settings, test deleting all sample check-ins and deleting a test account.
13. Open browser developer tools and test at 390 px. Check navigation, calendar, chips and chart scrolling.
14. Run `python3 -m unittest discover -s tests -v`: expect 8 passing tests.
15. Visit /charts-tests.html on the running server: expect 11 / 11 passed.

Verified during development: backend tests and chart tests; browser registration, check-in save/edit, calendar markers/details, saved-data chart summary, sample charts, and 390 px calendar with no page overflow. Backend tests verify deletion and separate-account access. No formal usability study or production security audit was performed.

## Add the prepared work to your GitHub repository

Save bloom-complete.bundle in Downloads.

If you don't have a clone yet:

```sh
cd ~/Documents
git clone https://github.com/CiciLi818/Group6-WICProject.git
```

Then, for an existing or new clone:

```sh
cd ~/Documents/Group6-WICProject
git status
```

If there are uncommitted changes, save and commit them on their current branch first. Do not discard them or use a hard reset.

```sh
git fetch origin
git fetch ~/Downloads/bloom-complete.bundle shohaani-complete-project:shohaani-complete-project
git switch shohaani-complete-project
git log --oneline -3
python3 server.py
```

The prepared branch already contains the commit. No copying, git add, or extra commit is needed. If this branch name already exists, use a fresh destination name such as shohaani-complete-review in the fetch command and switch to it instead; do not force-overwrite an existing branch.

After testing, open another Terminal tab:

```sh
cd ~/Documents/Group6-WICProject
git push -u origin shohaani-complete-project
```

Open https://github.com/CiciLi818/Group6-WICProject/pulls and create a pull request.

- Compare: shohaani-complete-project.
- Base: shohaani-charts for reviewing only this increment while the charts branch remains unmerged; use main if your earlier feature branches are already merged there.
- Title: Complete Bloom tracker with accounts, calendar and responsive design.

Ask your Git manager to review the new Python/SQLite backend before merging. This is a larger architecture change from the static Week 2 demo. If there are conflicts or earlier branches were squash-merged, have the Git manager reconcile the branches rather than force-pushing.

Suggested description:

```markdown
## Summary
- Add the Bloom visual design and responsive layouts.
- Replace demo authentication with local registration, login and logout.
- Store account-scoped check-ins in SQLite.
- Add optional flow, pain, mood, energy, symptoms and notes.
- Implement month navigation, calendar entry details, editing and deletion.
- Integrate pain and symptom charts, filters, sample mode and neutral summaries.
- Add delete-all-data and delete-account controls.

## Validation
- 8 backend integration tests passed.
- 11 chart calculation tests passed.
- Browser checks covered registration, save/edit, calendar details and chart integration.
- Checked mobile calendar at 390 px with no page overflow.

## Run
Use `python3 server.py`, then open http://127.0.0.1:8000.
Create a test account; old demo credentials are no longer used.

## Review notes
This replaces the active static demo with a Python/SQLite local app.
Legacy storage code is retained but not loaded by the new frontend.
Database files are ignored by Git. No real health data is included.
Not deployable on GitHub Pages; production hosting/security work remains separate.
Optional daily reminders are not included.
```

## Later changes

On your feature branch, after editing:

```sh
git status
git add path/to/changed-file
git commit -m "Describe the change"
git push
```

Never add data/, SQLite databases, real records, passwords or .env files. The included .gitignore excludes runtime data. Pushing code to GitHub does not host the running Python app. The app stays local unless you separately arrange backend hosting.
