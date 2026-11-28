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

The app opens a window where you can import one or more `.ics` files. All
imported calendars are included; remove any calendars you do not want to use.
Enter the number of uninterrupted free-time minutes and choose
**Find Next Availability**. The result appears in the window. Availability is
between 7:00 AM and 11:00 PM, without crossing those hours, within the next
year. Inputs are snapshots: export them again to get newer events.
