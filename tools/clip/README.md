# Clip tools (tracked in git so a container reset can't wipe them)

- vodcut.py   cut a range out of a Twitch VOD (only fetches the needed HLS segments)
- render.py   1080x1920 render from a JSON spec (layouts stack/cam/square/full, hook text, bleeps)
- hook.py     hook caption PNG with color emoji
- speedramp.py 1.3x chipmunk ramp, slow-mo ranges, full-screen meme cutaways with real sfx
- outro.py    flashbang + reaction GIF outro
- sfx/        vineboom, fart, fart_long, bruh (vidIQ sound library)

Big media (VOD cuts, finished clips) stays in gitignored media/; finished clips are
also backed up to the dashboard artifact so they survive a reset.
