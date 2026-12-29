# Contributing

We'd rather have a short list that works than a long one. A project fits if it:

- is written in Blood, or helps people write it
- is public, has a license and a README that says how to use it
- does something you can try today

You can add your own project. Say so in the pull request.

## Add an entry

1. Add a line to `projects.tsv`, with tabs between the columns.

   | Column | What to write |
   | --- | --- |
   | section | One of the existing sections |
   | repo | `owner/name` |
   | package | Folder holding the main `package.blood`, `.` for the top folder, or `-` if there is none |
   | status | The result from `scripts/check.sh`, or `untested`. Use `other` for something that isn't a Blood program |
   | commit | The first 12 characters of the commit you checked |
   | description | One plain sentence on what it does. No speed claims, since we don't measure them |

2. Run `python3 scripts/build_readme.py` to update the README.
3. Open a pull request. Name the Blood version and system you used.

`scripts/check.sh` compiles other people's code. Run it in a container.

We remove projects that disappear, change purpose or turn out to be unsafe.

## The weekly check

Every Monday [a workflow](.github/workflows/weekly.yml) runs `scripts/check.sh` with the newest Blood release. If a result or the release changed, it opens a pull request from the `weekly-check` branch. The branch is rewritten each time, so don't add commits to it. A maintainer decides whether to merge.
