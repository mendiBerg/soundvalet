# SoundValet

SoundValet is a small Windows 11 app that sits next to the clock. When you play
something new, whatever played before fades out and pauses. It shows the battery of
your headphones, and a 3D model of them that you can turn around.

This is the place for its downloads and for the library of 3D models.

## Download

The newest version is under [Releases](../../releases/latest).

## The library

When you connect headphones that are in the library, the app downloads their model
once and keeps it.

To add a model, open **Settings** in the app and choose **Add a 3D model**. The app
shows the model, asks which headphones it is for, and sends it here as a pull request.
It is checked before it shows up in the app for everyone.

### What a model looks like

Each one has a folder `library/<brand>-<model>` in lower case with three files:

| File | What it is |
| --- | --- |
| `model.glb` | glTF 2.0 in one binary file, at most 20 MB and 300,000 triangles, not compressed |
| `picture.png` | The same model on a transparent background, at most 1024 pixels |
| `info.json` | Which headphones it is for, who made it, and its licence |

```json
{
  "brand": "Example",
  "model": "Buds 2",
  "names": ["Example Buds 2"],
  "ids": ["0001004C-2024"],
  "by": "Who made it",
  "licence": "CC BY 4.0"
}
```

`names` are the names that the headphones have in Bluetooth, and `ids` their maker and
product number as Windows shows them. One of both is enough. An entry `view` with four
numbers may tell how the model is turned at first.

The licence is `CC0 1.0`, `CC BY 4.0`, `CC BY-SA 4.0` or `For SoundValet only`. The last
one means that the model may be shown in SoundValet and kept here, and nothing else.
Models are made by their makers, and not made or approved by the brands of the
headphones.

### Parts that move

The front looks along +Z, and up is +Y. A model may have parts that move. It is saved
with the lid shut and the earbuds in the case, and these nodes tell how they move:

- `lid`: its origin is on the hinge, which runs along its X axis. Its extras hold
  `{"open": 110}`, how many degrees it opens.
- `left` and `right`: the earbuds. Their extras hold where they are outside of the
  case, `{"out": {"translation": [x, y, z], "rotation": [x, y, z, w]}}`.

Without them the model stays as it is, and can still be turned around.

Points may have an attribute `_LIGHT` with four bytes from 0 to 255: how much light
gets there with the earbuds out, with them in, and with the lid shut. The fourth is
255.

### Checking

`python3 library.py check <folder>` checks a model. The list in `library/index.json` is
written by GitHub, so please don't change it by hand.
