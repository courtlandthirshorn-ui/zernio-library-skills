# Clip Machine state (tracked so a container reset can't wipe it)

posted.csv   one line per post: utc,clip,zernio_post_id,scheduled_for,title (sched.py reads it for the 3/24h cap)
queue.md     clips waiting to post, with source VOD + timestamps
memes.md     approved memes + sounds (ask the user before adding any new meme)
