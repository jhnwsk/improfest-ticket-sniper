# Improfest Workshop Ticket Monitor

Automated monitor for finding workshop ticket sales in the Improfest Facebook group. Watches for posts selling tickets to "Talk Less: Say More" and "Kill Your Comfort Zone" workshops.

## Features

- Continuous monitoring of Facebook group posts
- Searches for specific workshop names in Polish and English
- Filters for posts containing sale/selling keywords
- Terminal notifications when matches are found
- Configurable check intervals
- Prevents duplicate notifications

## Requirements

- Python 3.7+
- Facebook account with access to the target group
- Valid Facebook session cookies

## Installation

1. Install Python dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

### Step 1: Extract Your Facebook Cookies

You need to extract your Facebook session cookies from your browser. Here's how:

#### Option A: Using Browser Developer Tools (Recommended)

1. **Open Facebook in your browser and log in**
2. **Open Developer Tools**:
   - Chrome/Edge: Press `F12` or `Ctrl+Shift+I` (Windows/Linux) or `Cmd+Option+I` (Mac)
   - Firefox: Press `F12` or `Ctrl+Shift+I` (Windows/Linux) or `Cmd+Option+I` (Mac)
3. **Go to the Application/Storage tab**:
   - Chrome/Edge: Click "Application" tab → "Cookies" → "https://www.facebook.com"
   - Firefox: Click "Storage" tab → "Cookies" → "https://www.facebook.com"
4. **Find and copy these cookie values**:
   - `c_user` - Your Facebook user ID
   - `xs` - Session token (very important!)
   - `datr` - Date registered token
   - `sb` - Secure browsing token
   - `fr` - Facebook routing token

#### Option B: Using Browser Extension

You can use a cookie editor extension:
- Chrome: "EditThisCookie" or "Cookie-Editor"
- Firefox: "Cookie-Editor"

After installing:
1. Go to Facebook and log in
2. Click the extension icon
3. Export cookies as JSON
4. Find the cookies listed above and copy their values

### Step 2: Update config.json

Open `config.json` and replace the placeholder values:

```json
{
  "group_url": "https://www.facebook.com/groups/120917655237208/",
  "target_workshops": [
    "Talk Less: Say More",
    "Kill Your Comfort Zone"
  ],
  "check_interval_seconds": 300,
  "cookies": {
    "c_user": "123456789",
    "xs": "your_xs_token_here",
    "datr": "your_datr_here",
    "sb": "your_sb_here",
    "fr": "your_fr_here"
  }
}
```

**Important Notes:**
- The `xs` cookie is the most important for authentication
- Keep your cookies private - they provide access to your Facebook account
- Cookies expire after some time (days to weeks) and will need to be updated
- Never commit config.json with real cookies to version control

### Configuration Options

- `group_url`: Facebook group URL to monitor
- `target_workshops`: Array of workshop names to search for
- `check_interval_seconds`: How often to check for new posts (default: 300 = 5 minutes)
- `cookies`: Your Facebook session cookies

## Usage

Run the monitor:

```bash
python ticket_monitor.py
```

The script will:
1. Check the Facebook group every 5 minutes (configurable)
2. Look for posts containing your target workshop names
3. Filter for posts with sale/selling keywords
4. Display matching posts in the terminal
5. Keep track of seen posts to avoid duplicates

### Example Output

```
================================================================================
🎭 Improfest Workshop Ticket Monitor Started
================================================================================
Monitoring workshops: Talk Less: Say More, Kill Your Comfort Zone
Check interval: 300 seconds (5 minutes)
Group: https://www.facebook.com/groups/120917655237208/
================================================================================

Press Ctrl+C to stop monitoring

🔍 Fetching group page: https://www.facebook.com/groups/120917655237208/
📊 Found 25 posts on page

================================================================================
🎫 WORKSHOP TICKET FOUND! [2025-11-07 14:30:22]
================================================================================
Workshops: Talk Less: Say More
Author: Jan Kowalski
Posted: 2025-11-07 14:15:33
--------------------------------------------------------------------------------
Post content:
Sprzedam bilet na warsztat "Talk Less: Say More" w sobotę. Nie mogę przyjść.
Cena: 50 PLN. Kontakt: jan.kowalski@example.com
================================================================================

✓ No new workshop tickets found (checked 25 posts)

⏰ Next check in 300 seconds...
```

To stop monitoring, press `Ctrl+C`.

## Troubleshooting

### "Authentication failed. Your cookies may have expired."

Your Facebook cookies have expired. Extract fresh cookies from your browser and update `config.json`.

### "Could not find post elements in HTML"

This can happen for several reasons:
1. Facebook has changed their HTML structure (requires script updates)
2. The group content requires JavaScript to load (this script doesn't execute JS)
3. Your cookies don't have proper permissions for the group
4. Facebook is blocking automated access

### "Request timed out"

Facebook may be slow or blocking requests. The script will retry on the next interval.

### No posts are being found

1. Make sure you're a member of the Facebook group
2. Check that your cookies are valid by visiting Facebook in your browser
3. Verify the group URL is correct
4. The group might not have any recent posts

## Important Warnings

- **Terms of Service**: This script violates Facebook's Terms of Service. Use at your own risk.
- **Account Security**: Automated scraping may result in your Facebook account being flagged or banned.
- **Privacy**: This script only reads public group posts but uses your personal cookies.
- **Cookie Security**: Keep your config.json file secure and never share it.
- **Maintenance**: Facebook frequently changes their HTML structure, which may break the parser.

## Tips

1. **Check Interval**: Don't set check_interval_seconds too low (avoid < 180 seconds) to reduce chance of being detected/blocked
2. **Cookie Freshness**: Cookies typically last 1-2 weeks. If monitoring stops working, update cookies first
3. **Manual Verification**: Always verify posts by clicking through to Facebook before contacting sellers
4. **Multiple Workshops**: You can add more workshops to the `target_workshops` array

## How It Works

1. The script uses your Facebook cookies to make authenticated HTTP requests
2. It fetches the group page HTML
3. Parses the HTML using BeautifulSoup to extract posts
4. Searches for workshop names (case-insensitive, handles Polish characters)
5. Checks for sale/selling keywords (Polish and English)
6. Displays matching posts and marks them as seen
7. Sleeps for the configured interval and repeats

## License

Use at your own risk. Not affiliated with Facebook or Improfest.

## Support

This is a personal automation tool. Facebook's structure changes frequently, so maintenance may be needed. If posts aren't being detected, Facebook may have changed their HTML structure and the parsing logic in `ticket_monitor.py` may need updates.
