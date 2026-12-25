const base = window.SITE_BASE || "/";
const paragraphs = [...document.querySelectorAll(".transcript p[data-t]")];
const params = new URLSearchParams(location.search);

// The page has an <audio> element, a YouTube embed, or both with one of them hidden. Each is
// wrapped in the same small interface, so the rest of the page doesn't care which it is:
//   seek(seconds, play)  jump there; start playing unless play is false
//   cue(seconds)         get ready to start there without playing (browsers block autoplay)
//   onTime(fn)           call fn(seconds) as playback moves
//   now()                where playback is, in seconds
//   pause()              stop playing

function audioPlayer(audio) {
  return {
    seek(seconds, play) {
      audio.currentTime = seconds;
      if (play) audio.play().catch(() => {});
    },
    cue(seconds) {
      audio.addEventListener("loadedmetadata", () => (audio.currentTime = seconds), { once: true });
      audio.preload = "metadata";
      audio.currentTime = seconds;
    },
    onTime(fn) {
      audio.addEventListener("timeupdate", () => fn(audio.currentTime));
    },
    now: () => audio.currentTime || 0,
    pause: () => audio.pause(),
  };
}

// YouTube's IFrame Player API, on the privacy-enhanced youtube-nocookie.com host. The player
// loads with the page but never starts on its own.
function youtubePlayer(element) {
  const videoId = element.dataset.video;
  const listeners = [];
  let player, ready = false, start = 0, waiting = null, timer = 0, nudge = 0;

  const tick = () => {
    const seconds = player.getCurrentTime();
    for (const fn of listeners) fn(seconds);
  };
  const go = (seconds, play) => {
    const state = player.getPlayerState();
    if (play) {
      player.seekTo(seconds, true);
      player.playVideo();
      // Some browsers only let the viewer start a video, by pressing play on it. If it has
      // not started, leave it ready at that spot and bring the player into view.
      clearTimeout(nudge);
      nudge = setTimeout(() => {
        const now = player.getPlayerState();
        if (now !== YT.PlayerState.UNSTARTED && now !== YT.PlayerState.CUED) return;
        player.cueVideoById({ videoId, startSeconds: seconds });
        const frame = player.getIframe();
        frame.scrollIntoView({ block: "center", behavior: "smooth" });
        frame.parentElement.classList.add("nudge");
        setTimeout(() => frame.parentElement.classList.remove("nudge"), 2500);
      }, 1500);
    } else if (state === YT.PlayerState.UNSTARTED || state === YT.PlayerState.CUED) {
      player.cueVideoById({ videoId, startSeconds: seconds }); // seekTo would start playback
    } else {
      player.seekTo(seconds, true); // keeps playing or stays paused
    }
  };

  window.onYouTubeIframeAPIReady = () => {
    player = new YT.Player(element, {
      host: "https://www.youtube-nocookie.com",
      videoId,
      playerVars: { rel: 0, playsinline: 1, start: Math.floor(start) },
      events: {
        onReady() {
          ready = true;
          if (waiting) go(...waiting);
          waiting = null;
        },
        onStateChange(event) {
          clearInterval(timer);
          if (event.data === YT.PlayerState.PLAYING) timer = setInterval(tick, 500);
          if (event.data === YT.PlayerState.PLAYING || event.data === YT.PlayerState.PAUSED) tick();
        },
      },
    });
  };
  const script = document.createElement("script");
  script.src = "https://www.youtube.com/iframe_api";
  document.head.append(script);

  return {
    seek(seconds, play) {
      if (ready) go(seconds, play);
      else waiting = [seconds, play];
    },
    cue(seconds) {
      if (player) this.seek(seconds, false);
      else start = seconds; // the player isn't made yet: it will start there
    },
    onTime(fn) {
      listeners.push(fn);
    },
    now: () => (ready ? player.getCurrentTime() : start) || 0,
    pause: () => ready && player.pauseVideo(),
  };
}

// Times on the page are the transcript's. A place's own recording may begin earlier or
// later than the one that was transcribed (data-offset), so each player is wrapped to
// take and give transcript times.
const boxes = [...document.querySelectorAll("[data-player]")];
const made = new Map();
const timeListeners = [];

function playerIn(box) {
  if (!made.has(box)) {
    const offset = Number(box.dataset.offset) || 0;
    const raw = box.dataset.player === "youtube"
      ? youtubePlayer(box.querySelector("#youtube"))
      : audioPlayer(box.querySelector("audio"));
    raw.onTime((seconds) => {
      if (box === shown) for (const fn of timeListeners) fn(seconds - offset);
    });
    made.set(box, {
      seek: (seconds, play) => raw.seek(Math.max(seconds + offset, 0), play),
      cue: (seconds) => raw.cue(Math.max(seconds + offset, 0)),
      now: () => raw.now() - offset,
      pause: () => raw.pause(),
    });
  }
  return made.get(box);
}

// A visitor who chose to watch (or to listen) gets the same on the next sermon.
let shown = boxes.find((box) => !box.hidden) || null;
try {
  const liked = boxes.find((box) => box.dataset.player === localStorage.getItem("sermon-player"));
  if (liked && liked !== shown) {
    shown.hidden = true;
    liked.hidden = false;
    shown = liked;
  }
} catch (err) {
  /* no storage: the church's first choice stays */
}
let player = shown ? playerIn(shown) : null;

document.addEventListener("click", (event) => {
  const button = event.target.closest(".switch-player");
  const next = button && boxes.find((box) => box.dataset.player === button.dataset.to);
  if (!next || next === shown) return;
  const at = player.now();
  player.pause();
  shown.hidden = true;
  next.hidden = false;
  shown = next;
  player = playerIn(next);
  if (at > 1) player.cue(at);
  try {
    localStorage.setItem("sermon-player", next.dataset.player);
  } catch (err) {
    /* no storage: nothing to remember */
  }
});

function paragraphAt(seconds) {
  let found = paragraphs[0];
  for (const p of paragraphs) {
    if (Number(p.dataset.t) <= seconds) found = p;
    else break;
  }
  return found;
}

function show(seconds) {
  const p = paragraphAt(seconds);
  if (p) {
    p.closest("details")?.setAttribute("open", ""); // a spot in the folded part of a service
    p.scrollIntoView({ block: "center" });
    p.classList.add("flash");
    setTimeout(() => p.classList.remove("flash"), 2500);
  }
}

if (player) {
  document.addEventListener("click", (event) => {
    const target = event.target.closest("button[data-t]");
    if (!target) return;
    const seconds = Number(target.dataset.t);
    player.seek(seconds, true);
    if (target.classList.contains("chip")) show(seconds);
  });

  // Follow along: mark the paragraph being spoken.
  let active;
  timeListeners.push((seconds) => {
    const p = paragraphAt(seconds);
    if (p !== active) {
      active?.classList.remove("playing");
      p?.classList.add("playing");
      active = p;
    }
  });

  // ?t=123 from the scripture index or a topic: cue the player and show the spot.
  if (params.has("t")) {
    const t = Number(params.get("t")) || 0;
    player.cue(t);
    requestAnimationFrame(() => show(t));
  } else {
    // A whole service: have the player ready at the sermon, not at the first song.
    const start = Number(document.getElementById("transcript")?.dataset.start) || 0;
    if (start) player.cue(start);
  }
} else {
  // A sermon shown to read, with nowhere to play yet: a time leads to the words said then.
  document.addEventListener("click", (event) => {
    const target = event.target.closest("button[data-t]");
    if (target) show(Number(target.dataset.t));
  });
  if (params.has("t")) requestAnimationFrame(() => show(Number(params.get("t")) || 0));
}

// ?highlight=term from search: highlight matches and step through them.
if (params.has("highlight")) {
  try {
    await import(`${base}pagefind/pagefind-highlight.js`);
    new window.PagefindHighlight({ highlightParam: "highlight" });
  } catch (err) {
    /* highlight is a nicety; the page works without it */
  }
  const marks = [...document.querySelectorAll(".transcript mark")];
  if (marks.length) {
    const nav = document.getElementById("match-nav");
    const count = document.getElementById("match-count");
    let index = 0;
    const go = (i) => {
      marks[index].classList.remove("current");
      index = (i + marks.length) % marks.length;
      marks[index].classList.add("current");
      marks[index].scrollIntoView({ block: "center" });
      count.textContent = `${index + 1} of ${marks.length} matches`;
    };
    document.getElementById("match-prev").addEventListener("click", () => go(index - 1));
    document.getElementById("match-next").addEventListener("click", () => go(index + 1));
    nav.hidden = false;
    go(0);
  }
}

// Scripture popover: click a reference to read the passage (the translation the site is set to show).
const pop = document.getElementById("verse-pop");
const chapterCache = new Map();

function loadChapter(book, chapter) {
  const key = `${book}/${chapter}`;
  if (!chapterCache.has(key)) {
    chapterCache.set(key, fetch(`${base}bible/${key}.json`).then((r) => (r.ok ? r.json() : [])));
  }
  return chapterCache.get(key);
}

async function passage(book, c, v, ec, ev) {
  const out = [];
  if (!c) return out;
  const lastChapter = ec || c;
  for (let ch = c; ch <= lastChapter && out.length < 40; ch++) {
    const verses = await loadChapter(book, ch);
    verses.forEach((text, i) => {
      const n = i + 1;
      if (v) {
        if (ch === c && n < v) return;
        const end = ev || (ec ? 0 : v);
        if (ch === lastChapter && end && n > end) return;
      }
      if (text) out.push({ n: lastChapter > c ? `${ch}:${n}` : n, text });
    });
  }
  return out;
}

function placePop(anchor) {
  pop.style.left = pop.style.top = "";
  if (window.innerWidth < 640) return; // bottom sheet on phones (CSS)
  const rect = anchor.getBoundingClientRect();
  const width = pop.offsetWidth;
  const left = Math.max(12, Math.min(rect.left, document.documentElement.clientWidth - width - 12));
  let top = rect.bottom + 8;
  if (top + pop.offsetHeight > window.innerHeight - 12) top = Math.max(12, rect.top - pop.offsetHeight - 8);
  pop.style.left = `${left + window.scrollX}px`;
  pop.style.top = `${top + window.scrollY}px`;
}

async function openPop(anchor) {
  const [book, c, v, ec, ev] = anchor.dataset.r.split("|").map((x, i) => (i ? Number(x) || 0 : x));
  const label = anchor.dataset.label;
  document.getElementById("verse-pop-title").textContent = label;
  document.getElementById("verse-pop-sermons").href = anchor.href;
  // Link to read the passage elsewhere ([bible.link] in site.toml); absent when not set.
  const elsewhere = document.getElementById("verse-pop-link");
  if (elsewhere) elsewhere.href = elsewhere.dataset.url.replace("{ref}", label.replace(/ /g, "+"));
  const body = document.getElementById("verse-pop-body");
  body.textContent = "Loading…";
  pop.hidden = false;
  placePop(anchor);
  const verses = await passage(book, c, v, ec, ev);
  body.replaceChildren();
  if (!verses.length) {
    body.textContent = elsewhere
      ? `Open the ${elsewhere.dataset.label} link below to read this passage.`
      : "This passage isn't available here.";
  }
  for (const verse of verses.slice(0, 40)) {
    const sup = document.createElement("sup");
    sup.textContent = verse.n;
    body.append(sup, `${verse.text} `);
  }
  if (verses.length > 40) body.append("…");
  body.scrollTop = 0;
  placePop(anchor);
}

if (pop) {
  document.addEventListener("click", (event) => {
    const anchor = event.target.closest("a[data-r]");
    if (anchor && !event.ctrlKey && !event.metaKey && !event.shiftKey) {
      event.preventDefault();
      openPop(anchor);
    } else if (!event.target.closest("#verse-pop") || event.target.id === "verse-pop-close") {
      pop.hidden = true;
    }
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") pop.hidden = true;
  });
}

// Save as PDF: the browser's print window does the work, and the print styles in
// style.css lay the page out as a plain document. The summary sits in a closed fold,
// which would print closed, so open it for the printout and put it back afterwards.
const about = document.querySelector("details.about");
let aboutWasOpen = null;
window.addEventListener("beforeprint", () => {
  if (about && aboutWasOpen === null) {
    aboutWasOpen = about.open;
    about.open = true;
  }
});
window.addEventListener("afterprint", () => {
  if (about && aboutWasOpen !== null) about.open = aboutWasOpen;
  aboutWasOpen = null;
});
document.querySelector(".save-pdf")?.addEventListener("click", () => window.print());
