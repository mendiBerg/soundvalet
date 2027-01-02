# SoundValet

SoundValet is a small Windows app that sits next to the clock and looks after your sound
and your headphones.

- **One sound at a time.** When you play something new, whatever played before fades out
  and pauses. It continues when the new one ends.
- **One shortcut for everything.** Ctrl+Shift+F9 pauses all media, and continues it on
  the next press.
- **AirPods and Beats.** Battery levels in the window, and in a small popup when you open
  the case. Media pauses when you take an earbud out.
- **Your headphones in 3D.** Turn the model around with the mouse. The AirPods Pro 2 are
  move with the real ones: the lid, and each earbud in or out of the case. Other models
  come from the library below, and all of them are on your PC.
- **Connects by itself.** The headphones you used last connect when you come to the PC,
  but only while you use the keyboard or the mouse. When you disconnect them, or a phone
  takes them, they stay disconnected until you press **Connect**. You can change this in
  Settings.
- **Starts with Windows and keeps itself up to date**, if you want it to.

While AirPods play sound, they report only one of the two earbuds, so taking out the
other one may not pause.

This is the place for the downloads and for the library of 3D models.

## Download

1. Get `SoundValet-X.Y.Z-Setup.exe` from the newest version under [Releases](../../releases).
2. Open it. It installs for you only, and needs no administrator.
3. The file is not signed, so Windows may say that it protected your PC. Choose
   **More info**, then **Run anyway**.

It needs Windows 11, or Windows 10 from version 1809, with 64 bit. To remove it, use
Windows Settings > Apps.

## The library

| | Headphones | Notes |
| --- | --- | --- |
| <img src="library/apple-airpods-pro-2/picture.png" width="140" alt="Apple AirPods Pro 2"> | Apple AirPods Pro 2 | Also built into the app, which does not download it again |
| <img src="library/jabra-elite-4-active/picture.png" width="140" alt="Jabra Elite 4 Active"> | Jabra Elite 4 Active | Dark blue, with a case that opens |
| <img src="library/razer-barracuda-x/picture.png" width="140" alt="Razer Barracuda X"> | Razer Barracuda X | |

The installer puts these on your PC. Models that are added later are downloaded once, by
themselves, and kept. The app loads only the one of your headphones.

To add a model, open **Settings** in the app and choose **Add a 3D model**. The app
shows the model, asks which headphones it is for, and sends it here as a pull request.
It is checked before it shows up in the app for everyone. New models are looked at twice
a day. Sending one needs a free GitHub account.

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

---

Created by Mendi Berg. Not connected to Apple, Jabra, Razer or other makers of headphones.
