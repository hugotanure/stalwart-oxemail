# Stalwart with the oxemail logo

oxemail runs [Stalwart](https://github.com/stalwartlabs/stalwart) 1.0.1, licensed under the
[GNU Affero General Public License v3.0](https://www.gnu.org/licenses/agpl-3.0.html) (AGPL-3.0-only), with one
modification: the logo it embeds in calendar e-mails.

## What changed

Stalwart attaches a built-in logo to every calendar invitation (iMIP) and calendar alarm e-mail. The logo is the
constant `DEFAULT_LOGO_BASE64` in `crates/common/src/lib.rs`: a base64 PNG, 4302 bytes in lines of 76 characters
joined by CRLF. The open-source edition can't configure another logo.

oxemail replaces the value of that constant with the oxemail logo and changes nothing else. There are two equivalent
ways to apply the change:

- **To the binary**, as oxemail deploys it. [`logo/patch_logo.py`](logo/patch_logo.py) finds the original constant in the
  official `stalwart` binary (`stalwartlabs/stalwart@sha256:b9da4df8b4efc06bc926dd6e990bdeb0ad7b9261a7c3893d74b0461a00bb389b`).
  It checks the constant's SHA-256 and writes the new logo over it, byte for byte. The new PNG is padded with a
  `tEXt` chunk, so the base64 keeps the same length and line layout. See the [`Dockerfile`](Dockerfile).
- **To the source**: build Stalwart v1.0.1 (tag `v1.0.1`, commit `23b6975`) after you set `DEFAULT_LOGO_BASE64` in
  `crates/common/src/lib.rs` to the base64 of [`logo/oxemail-logo.png`](logo/oxemail-logo.png). The base64 must be split into
  lines of 76 characters joined by `\r\n`.

## Corresponding source

The corresponding source of the modified program is:
- the upstream source of Stalwart v1.0.1, at https://github.com/stalwartlabs/stalwart/tree/v1.0.1;
- the files in this repository: the patch script, the logo, the Dockerfile, and this explanation.

## Build

```sh
docker build -t stalwart-oxemail:1.0.1 .
```

The build stops if the official binary does not contain the original logo exactly once.
