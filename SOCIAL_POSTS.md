===== LINKEDIN POST =====

I built a tool that connects your Strava account to Claude — so you can just *talk* to Claude about your runs.

No dashboards. No CSV exports. Just chat.

You ask: "How was my training this week?"
Claude responds with your actual mileage, pace trends, and coaching suggestions — pulled live from Strava.

It works as an MCP (Model Context Protocol) server, the same way Claude connects to Gmail or Google Calendar. Set it up once in ~5 minutes, and it just works.

A few things I wanted to get right:
→ No Strava Premium needed — the API is free for all users
→ Tokens stay on your machine only, never sent anywhere
→ 5 tools exposed to Claude: recent runs, weekly stats, monthly stats, coaching summary, athlete profile

Example prompts that work really well:
• "Am I overtraining? Compare this week to last week"
• "What should I focus on next month based on my recent runs?"
• "How has my pace improved over the last 30 days?"

It's open source. Repo link in comments — step-by-step setup in the README.

If you're a runner who uses Strava and Claude Desktop, give it a try and let me know what you think.

#Python #MCP #Strava #OpenSource #RunningTech #AITools #Claude #SideProject

---
[GitHub repo link in comments 👇]


===== X / TWITTER THREAD =====

Tweet 1:
I built a Strava → Claude MCP server so you can just ask Claude about your runs 🏃

"How was my training this week?"
"Am I overtraining?"
"What should I focus on next month?"

Claude pulls your real Strava data and coaches you. Open source, free, 5-min setup 🧵

Tweet 2:
It works exactly like the Gmail or Google Calendar connector in Claude Desktop.

Add it to your config once → restart Claude → start chatting.

No Strava Premium needed. The API is free for all users.

Tweet 3:
5 tools exposed to Claude:

• get_recent_runs — last N runs with pace, HR, elevation
• get_weekly_stats — km, time, avg pace for any week
• get_monthly_stats — mileage + week-by-week breakdown
• get_coaching_summary — training load for AI analysis
• get_athlete_profile — your all-time stats

Tweet 4:
Setup is ~5 minutes:

1. Create free Strava API app at strava.com/settings/api
2. git clone + pip install -e .
3. cp .env.example .env → add your credentials
4. python scripts/auth.py → browser opens, click Authorize
5. Add to Claude Desktop config
6. Restart Claude → done

Tweet 5:
Your tokens stay on your machine only. Nothing goes anywhere except Strava's API and Claude via MCP.

Repo + full README 👇
github.com/supreetsingh672/strava-coach-mcp

Drop a ⭐ if you find it useful — and reply with features you'd want next!
