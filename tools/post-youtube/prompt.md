Put this sermon's video up on YouTube for $church.

How this church posts to YouTube:

$how

What to use, all from the material below:

- The video is the sermon's video when the material lists one, and otherwise the
  recording when that is a video. If there is only audio, stop: a step that makes a video
  has to come first.
- The title and the description are the wording written for the place `$place`. Use
  them exactly. Do not rewrite them.
- The picture, when the sermon has one, is the video's thumbnail.
- The subtitle file, when the sermon has one, is uploaded as the video's captions.
- Visibility: $visibility. Playlist to add it to: $playlist (nothing here means none).
- Set the recording date to the sermon's date.

Hand back, under the place `$place`: `id` (the video's id), `url` (its address,
beginning https://) and `at` (the time it went up, as an ISO time with its zone).

If anything fails, hand back `null` and say what failed. Do not post twice: before you
upload, look for a video with this title already on the channel.
