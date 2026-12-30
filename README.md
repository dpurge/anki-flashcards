# Anki flashcards

## Build

Build with `task`:

```sh
task clean build
task build APKG=grc-grek-vocabulary
```

Build with `anki-build`:

```sh
uv run anki-build --help
uv run anki-build build ./dat/lang-vocabulary/deu/flashcard.yml -o ./out/german.apkg
uv run anki-build build ./dat/lang-vocabulary/fas/flashcard.yml -o ./out/farsi.apkg
uv run anki-build build ./dat/lang-vocabulary/tur/flashcard.yml -o ./out/turkish.apkg
```

## Media: audio, video and images

Declare media files in `flashcard.yml` as glob patterns **relative to the `flashcard.yml` file**
(`**` matches subfolders):

```yaml
audio:
  - audio/*.mp3
video:
  - video/**/*.mp4
image:
  - image/*.svg
```

The three keys are equivalent, they only group the declarations. An empty list (`audio: []`) adds nothing.

The build copies every matched file into the package under its **file name only** (folders are dropped):
`image/flags/de.svg` is referenced as `de.svg`.

The build stops with an error when

- a pattern matches no file (usually a typo), or
- two matched files have the same name in different folders, because Anki's media folder is flat.

### Referencing media from cards

In a note field (a CSV or YAML data file), by file name:

| Media | Reference |
|---|---|
| Audio, video | `[sound:word.mp3]`, `[sound:clip.mp4]` |
| Image | `<img src="de.svg">` |

In a card template (`qfmt` / `afmt`) or in the model CSS, use a fixed file name that starts with `_`, for example
`<img src="_logo.svg">`.

Put the full reference (`[sound:word.mp3]` or `<img ...>`) in the note field. A bare file name in a field
is not recognised as media and the file is left out of the package.

### Which files end up in the package

The Anki exporter keeps only media that cards actually use:

| Where the file is referenced | Is it in the package? |
|---|---|
| In a note field | Yes |
| Only in a template or in the CSS | Yes, **only if the file name starts with `_`** (for example `_logo.svg`) |
| Nowhere | No, a declared file that nothing references is left out |

So a file that is missing from the package is almost always not referenced by any note, or is referenced
only from a template without the `_` prefix.
