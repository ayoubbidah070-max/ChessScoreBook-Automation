# Chess Score Book Facebook Automation

Automates three English Facebook Page posts per day for the Chess Score Book.

## What it does
1. Chooses a post idea from chess tips, strategy/tracking, and product promotion.
2. Generates a clean background image with the OpenAI Images API.
3. Adds the exact hook typography locally with Pillow.
4. Publishes the image and caption to your Facebook Page, including the Gumroad link.

The image generator does **not** publish to Facebook. GitHub Actions runs the Python script on a schedule; the APIs generate and publish the content.

## Before publishing
Add these values in **GitHub → repository → Settings → Secrets and variables → Actions → New repository secret**:

- `OPENAI_API_KEY`
- `FACEBOOK_PAGE_ID`
- `FACEBOOK_PAGE_ACCESS_TOKEN`

Never paste API keys or page tokens into source code or commit them to this repository.

Optional repository variable:
- `OPENAI_IMAGE_MODEL` (defaults to `gpt-image-1`)

## First test
1. Add the three secrets above.
2. Open **Actions** and enable workflows if GitHub asks.
3. Select **Chess Score Book Facebook Posts**.
4. Click **Run workflow** to test a single post.
5. Check the Facebook Page before relying on the scheduled runs.

## Schedule
The workflow runs at 14:00, 18:00 and 00:00 UTC (three posts per day). This is approximately 9 AM, 1 PM and 7 PM US Eastern during standard time; it shifts by one hour during daylight saving time.

## Safety
The workflow is not active for publishing until all three secrets are configured. Keep the repository private if you later add any non-secret business information.