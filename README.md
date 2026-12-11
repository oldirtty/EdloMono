# About Edlo Mono

Edlo Mono is a fork of [Edlo](https://github.com/ehamiter/Edlo) by Eric Hamiter. It keeps Edlo's dotted zero and tailless lowercase el, and expands the family:

* Five weights: Light, Regular, Medium, SemiBold and Bold, each with an Italic (10 TrueType variants).
* Added glyphs that the original lacks: `Ã ã Õ õ Ñ ñ Ç ç`.
* Pre-patched [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) build (`EdloMono Nerd`).

Edlo Mono is an independent derivative and is not made or endorsed by Eric Hamiter or Stephen G. Hartke.

### About the original Edlo

![Edlo specimen](https://github.com/oldirtty/EdloMono/raw/master/edlo.png)

### Version 1.00

Edlo is a modified version of Stephen G. Hartke's [Aurulent Sans](http://www.dafont.com/aurulent-sans-mono.font), which I thought was beautiful, but hazardous for programming because the similarities between zeroes and ohs and ones and els were too close for comfort.

Edlo is the marriage of these edits and Mr. Hartke's original vision. The zero now has a dot in the middle of it, and the lowercase el has its left leg chopped off, making all of these characters unique.

### Installation

On Linux, install the fonts in your user fonts directory and refresh the font cache. Choose one of the two methods.

**From a release**

Download `EdloMono.zip` from the [latest release](https://github.com/oldirtty/EdloMono/releases/latest). It contains the base fonts and the Nerd Font build in a single `EdloMono` folder.

```sh
unzip EdloMono.zip -d ~/.local/share/fonts/
fc-cache -f
```

To install only one of the two sets:

```sh
unzip EdloMono.zip 'EdloMono/EdloMono-*' -d ~/.local/share/fonts/       # base fonts
unzip EdloMono.zip 'EdloMono/EdloMonoNerd-*' -d ~/.local/share/fonts/   # Nerd Font build
fc-cache -f
```

**From the repository**

```sh
mkdir -p ~/.local/share/fonts/
cp -r fonts/EdloMono ~/.local/share/fonts/
cp -r fonts/EdloMonoNerd ~/.local/share/fonts/   # optional: Nerd Font build
fc-cache -f
```

The Nerd Font build is in `fonts/EdloMonoNerd`. The font families are `EdloMono` (base) and `EdloMono Nerd` (patched). Check the installation with `fc-list | grep -i edlomono`, then select the family in your terminal or editor.

The variants are generated from `sources/edlo.ttf` with `scripts/make_variants.py` and `scripts/patch_nerd.sh`.

### Copyright and Trademark Information

Aurulent Sans: Copyright © 2007 Stephen G. Hartke
Edlo: Copyright © 2011 by Eric Hamiter

Edlo Mono is licensed under the SIL Open Font License 1.1. See the [`LICENSE`](LICENSE) file.

The Nerd Font builds also contain glyph sets from other projects, each under its own license; see the Nerd Fonts repository.

All other brands and product names not specifically listed are trademarks or registered trademarks of their respective owners.

### License

Edlo Mono is licensed under the SIL Open Font License 1.1. See [`LICENSE`](LICENSE) for the full license text and copyright notices.

Edlo is based on Aurulent Sans by Stephen G. Hartke and was modified by Eric Hamiter. The OFL requires derivatives to stay under the same license, and Edlo Mono does.
