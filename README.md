# Mansi's wedding invitation

A single-page invitation: a 3D envelope opens, a satin bow unties, and the page scrolls through the countdown, a scratch-to-reveal photo, the location, each celebration and the dress code.

Built with React, TypeScript, Vite, Tailwind CSS, Three.js (React Three Fiber) and Motion.

## Run it

```sh
npm install
npm run dev
```

`npm run build` writes the finished site to `dist/`, which any static host can serve.

## Change the details

Edit [`src/config/wedding.ts`](src/config/wedding.ts). Names, monogram, dates, venue, events and dress code all live there. The page title and description are in `index.html`.

- **Photo:** put it in `public/photos/`, then set `photo: { src: '/photos/us.jpg', alt: 'Describe the photo' }`. Portrait photos suit the oval frame.
- **Music:** put a file you have the rights to in `public/audio/`, then set `audio: '/audio/song.mp3'`. The sound button appears by itself.
- **Countdown:** `date` needs a UTC offset, for example `2027-11-20T18:00:00+05:30`.

## Change the look

- Colours and fonts: `@theme` in `src/index.css`
- Timing of the envelope opening: `src/three/timeline.ts`
- Artwork: the finished pictures are in `public/art/`. Replace any of them with an image of the same shape, for example a sketch of your real venue as `venue.webp`.

### Re-render the artwork

You only need this to change the modelled petals, satin, bow, card or curtains. Each is a 3D model in `scripts/render/`, rendered with Blender's Python package (Python 3.11):

```sh
uv venv --python 3.11 .blender.local
uv pip install --python .blender.local bpy numpy scipy pillow
PYTHON=$PWD/.blender.local/bin/python zsh scripts/render/all.sh
```

The loading screen uses `cover-*.webp`, stills of the closed envelope without its seal. Retake them if the petals change.

To render one picture, name it: `python scripts/render/card.py card-phone`. Set `ART_SCALE=0.5 ART_SAMPLES=24` for quick drafts. The renderer is set up for Apple graphics chips (`METAL` in `studio.py`).

## Checks

```sh
npm run typecheck
npm run lint
npm run build
```

The earlier plain HTML version is kept in `legacy/`.
