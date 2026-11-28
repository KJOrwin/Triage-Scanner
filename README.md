# Calendar-organiser
Project for the Build for Good Buildathon (28/11/2026).

## Read events from an exported calendar

This reads an `.ics` export locally; it does not connect to Google or require
API credentials.

1. In Google Calendar, open **Settings > Import & export > Export** and
   download the calendar archive.
2. Extract the archive and locate the `.ics` files for the calendars you want
   to use.
3. Install dependencies and start the program:

   ```powershell
   python -m pip install -r requirements.txt
   python main.py
   ```

When prompted, enter each `.ics` file path on its own line, then press Enter
on a blank line to finish. Then enter how many minutes of uninterrupted free
time you need. The program checks events across all supplied files and reports
the next time that duration is available (between 7:00 AM and 11:00 PM,
without crossing those hours, within the next year). It does not list the
events. Inputs are snapshots: export them again to get newer events.
