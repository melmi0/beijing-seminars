# Beijing Seminars

English-language mathematics and theoretical physics seminars in Beijing.

[View the schedule](https://melmi0.github.io/beijing-seminars/) · [Calendar feed](https://melmi0.github.io/beijing-seminars/seminars.ics)

In Google Calendar on a computer, select **Other calendars → + → From URL** and paste the following address. Use the same address in each account. A one-time file import will miss later changes.

```text
https://melmi0.github.io/beijing-seminars/seminars.ics
```

The schedule is an independent selection. Check the original announcements for access, changes and cancellations. Times on the site are in Beijing time. Calendar clients convert from UTC to your configured time zone. Events indicate whether English is explicitly confirmed or strongly inferred.

## Maintenance

GitHub Pages serves this directory from main. The website reads seminars.ics directly. A separate scheduled briefing handles discovery and publication. Hosting alone does not discover events.

Use Python 3.10+ in a working copy with the current feed. Run `python calendar_feed.py < changes.json` and `python calendar_feed.py --check`. Publish only the resulting seminars.ics after reviewing the diff. No external packages are required.

Supply a JSON array of changes. Each new or revised talk needs all of these fields.

| Field | Value |
| --- | --- |
| id | Permanent local part of the UID, such as 20261229-ymsc-xu. Keep it across date changes. |
| start, end | Beijing time in YYYY-MM-DD HH:MM format |
| title, speaker, series, location | Public announcement details, with affiliation in parentheses after the name |
| summary | Short original description |
| language | confirmed or likely |
| evidence | Why the presentation is expected to be entirely in English |
| url | Public HTTPS announcement |

For a confirmed cancellation, submit only id and the boolean cancel set to true. A missing listing is insufficient evidence. Match a talk by speaker, host and topic. Distinguish repeat appearances at different institutes. Check for venue and time changes before adding a new UID. Updates preserve UIDs and increment SEQUENCE. Unchanged entries retain their timestamps. The feed uses CRLF and UTF-8 with folded lines. Preserve the original line endings when transferring it.

Do not include credentials, meeting passwords, private links, personal schedules or messages. Only publish information intended for the public.
