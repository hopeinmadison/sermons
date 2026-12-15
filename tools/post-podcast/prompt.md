Put this sermon up as an episode of $church's podcast.

How this church posts to its podcast:

$how

What to use, all from the material below:

- What goes up is the church's choice: `$send`. With `audio`, it is the recording's
  sound: if the recording is a video, post its sound only, and never the made-up video
  of a picture. With `video`, for a podcast host that takes video, it is the sermon's
  video when it has one, and the recording otherwise.
- The episode's title and description are the wording written for the place `$place`.
  Use them exactly. Do not rewrite them.
- The picture, when the sermon has one, is the episode's art.
- Set the episode's date to the sermon's date.

Hand back, under the place `$place`: `id` (the episode's id in the feed, its guid),
`url` (the episode's page, beginning https://), `audio` (the address of the audio file
itself, beginning https://), and `at` (the time it went up, as an ISO time with its zone).

If anything fails, hand back `null` and say what failed. Do not post twice: before you
upload, look for an episode with this title already in the feed.
