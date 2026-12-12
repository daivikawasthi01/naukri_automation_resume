# naukri_automation_resume

Re-uploads your resume to your Naukri profile so it shows as recently updated.
It reuses a copy of your logged-in Chrome profile, so no email or password is stored anywhere.

Works on macOS with Google Chrome.

## Requirements
- macOS
- Google Chrome
- Python 3.8 or newer

## Setup
1. Clone and enter the repo:

       git clone https://github.com/daivikawasthi01/naukri_automation_resume.git
       cd naukri_automation_resume

2. Install dependencies:

       python3 -m venv venv
       ./venv/bin/pip install -r requirements.txt

3. Put your resume PDF in the project folder as `Daivik_Awasthi_Resume.pdf`.
   To use another file name, change `RESUME_PATH` in `naukri.py`.

4. Log in once. This opens a Chrome window using a dedicated profile (`naukri_profile/`):

       ./venv/bin/python naukri.py --login

   Log in to Naukri in that window. The session is saved in `naukri_profile/`, so no email or password is stored anywhere.

5. Run it:

       ./venv/bin/python naukri.py

   Success prints `Resume updated successfully`.
   The browser runs with a visible window because Naukri blocks headless Chrome ("Access Denied").
   On failure it saves `error_screenshot.png` to help debugging.

## Run it every day
`run_naukri.sh` runs the script and appends to `naukri_log.txt`.

    crontab -e

Add (change the path and time):

    30 9 * * * /full/path/to/naukri_automation_resume/run_naukri.sh

Cron needs permission to run on macOS: System Settings > Privacy & Security > Full Disk Access, add `/usr/sbin/cron`.
The Mac must be awake at the scheduled time.

## Troubleshooting
- **"Naukri session expired"**: run `./venv/bin/python naukri.py --login` again.
- **"No saved session"**: run step 4.
- **"Access Denied"**: do not set `HEADLESS=1`.
- **"Resume not found"**: check the file name in step 3.
- **Keychain prompt on first run**: allow it. Chrome uses the Keychain to encrypt its own cookies.
- The Mac must be awake and logged in at the scheduled time, since the browser window is visible.
