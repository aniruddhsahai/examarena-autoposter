# Exam Arena auto-poster: one-time setup

Never paste passwords or tokens into a chat. They go only into GitHub Secrets.

## 1. GitHub
1. Create a free account and a new **public** repository (the media must be publicly reachable; secrets stay hidden).
2. "Add file > Upload files": drag in everything from this folder, including `media`.
3. The `.github` folder is often hidden on computers. If it did not upload, use "Add file > Create new file", name it `.github/workflows/post.yml` and paste the contents.
Note: future posts in `media` and `queue.json` are visible to anyone who finds the repository.

## 2. Facebook and Instagram (developers.facebook.com)
1. Create an app of the business type, using your own Facebook login (the Page admin).
2. In Graph API Explorer request: pages_show_list, pages_read_engagement, pages_manage_posts, instagram_basic, instagram_content_publish (and business_management if your Page sits in a business portfolio).
3. Extend the user token to long-lived in the Access Token Debugger, then call `me/accounts` with it and copy the Exam Arena Page token.
4. Add privacy policy https://examarena.online/privacy and switch the app to **Live**. Posts from a development-mode app may be visible only to you.
5. GitHub > Settings > Secrets and variables > Actions, add:
   - FB_PAGE_ID = 824983054040545
   - FB_PAGE_TOKEN = the Page token

## 3. YouTube (console.cloud.google.com)
1. New project, enable "YouTube Data API v3".
2. Set up the OAuth consent screen (External) and publish it to **In production**, otherwise the login expires after 7 days.
3. Create an OAuth client of type Web application, with redirect URI https://developers.google.com/oauthplayground
4. At developers.google.com/oauthplayground, open the gear, tick "Use your own OAuth credentials", authorise the scope https://www.googleapis.com/auth/youtube.upload with the Exam Arena channel, and exchange the code for tokens.
5. Add secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.

## 4. Test, then go live
- Actions tab > Post to social > Run workflow, leave "Test without posting" ticked. This checks the queue only, not your tokens.
- To post for real, run it again with the box unticked. It posts today's item, so only do this when you want it live.
- Check the first post from a logged-out browser, and check that the YouTube video is Public.
- After that it runs daily at about 6:50 pm IST and posts only on dates listed in queue.json.
- Do not also schedule the same posts in Metricool, or they will appear twice.
- If a run fails, GitHub shows it in red. Copy the error text (never a token) to Claude.

## Adding new weeks
Upload the new media files and replace queue.json. Keep posted.json.

## AI label
If the Friday video was made with AI, turn on the AI label in Instagram and Facebook after it posts. YouTube is marked automatically.
