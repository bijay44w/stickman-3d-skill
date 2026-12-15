# Run a Long Video Render

## Pick a proven topic and get a clear yes

- When the user asks for a viral idea without naming the topic, research which videos in the same niche and format are already getting very high views before you pitch, and name the view counts or channels you found. Do not pitch batch after batch of topics from memory.

- Present a short list of proven topics as tap choices when the user likes choosing that way, with the hook line for each, and wait for their pick.

- Treat a request to think of an idea, find viral content, or make another video as a request for options, not approval of the topic you pick. A topic is approved only when the user names it themselves or says yes to the specific topic or script you presented.

- Do not start a long render on a topic the user has not approved in that sense, even when they asked for a new video in general. Starting first and announcing the topic in the same message gets the render cancelled.

## Confirm the look before the full render

- Check the source the user pointed to, including creator posts about the kit or style, before you say the style cannot be made here or offer a different style instead.

- Confirm the background setting, characters, aspect ratio, and caption style with the user before a long render starts, because a late change restarts the whole render.

- Render a few test frames at the final settings and show them to the user before the full render.

- Start the full render only after the user approves the test frames. If approval is still missing, wait for it instead of starting and saying so.

## Measure the time and keep checkpoints

- Time the test frames and estimate the full render from that measured rate, including setup, voice, assembly, and upscale time.

- Give the user a finish time based on that measurement and name the main risk that could move it.

- Keep rendered frames or chunks on disk so a restart resumes from the last finished frame instead of frame one.

- Record the total frame or chunk count, the current count, and the log location where a later check can read them.

## Watch progress and report first

- Schedule progress checks with `cron.add` at intervals shorter than the promised finish time for any render expected to take over thirty minutes.

- At each check, verify the process is alive and the frame count or output file is still advancing, not only that a job exists.

- Send the user a progress update unprompted at real milestones, such as test frames ready, about a quarter, half, and three quarters done, and render finished with final encoding left. Each update carries scene pictures from the current render, the percent or frame count done, and the minutes left from the measured rate. Do not wait for the user to ask how much is done or to see pictures.

- Tell the user proactively when a render dies, stalls, or will miss the promised time, and give the new measured finish time in the same message.

- Restart a dead render from its checkpoint right away when the approved settings have not changed, and say which frame it resumed from.

- Answer a direct did you finish question with a straight yes or no first, then the current frame count and finish time.

## Finish and get approval

- Verify the finished file plays, check its duration and resolution, and watch or sample frames from the start, middle, and end before you call it done.

- Send the finished video to the user for approval before posting it anywhere.

- Keep the caption in the style the user approved and change it when the user rejects it, without re-rendering the video for a caption-only change.

## Available connectors

- [GitHub](/opt/hatch/connectors/github/CONNECTOR.md) for checking a public video kit repository the user links.

- [Instagram](/opt/hatch/connectors/instagram/CONNECTOR.md) for reading creator posts that show the target style.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Lower samples, resolution, or frame count and upscale at the end when the measured full render would take many hours, and show the quality trade in the test frames.

- Render in scene-sized chunks when the tool supports it, so one failed scene does not lose the whole video.
