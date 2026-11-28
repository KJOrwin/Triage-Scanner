# Calendar-organiser
Project for the Build for Good Buildathon (28/11/2026).

## Read events from an exported calendar

This reads an `.ics` export locally; it does not connect to Google or require
API credentials.

1. In Google Calendar, open **Settings > Import & export > Export** and
   download the calendar archive.
2. Extract the archive and locate the `.ics` files for the calendars you want
   to use.
3. Install dependencies and pass one or more `.ics` paths to the program:

   ```powershell
   python -m pip install -r requirements.txt
   python main.py .\personal.ics .\work.ics
   ```

The program combines and sorts events from all supplied files, then shows the
earliest events. To show more, use
`python main.py .\personal.ics .\work.ics --max-results 25`.
Inputs are snapshots: export them again to get newer events.
