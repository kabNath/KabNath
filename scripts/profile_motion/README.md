# KabNath — Animated profile design (complete package)

This archive includes one main animated hero and eleven original animated project covers, all with light/dark paths and static reduced-motion fallbacks. The hero uses an identical pure-white, borderless design for both themes; project covers retain separate dark/light artwork. Open **APERCU.html** after extracting the entire archive. Theme and pause controls work offline; no assets are fetched over the network.

## Integration scope

- Replace only the main hero in `assets/profile/`, the 11 covers in `assets/profile/projects/`, their matching alt text, and the hero display width in the profile README.
- Keep the profile title, introduction, links, text, project classification and grid, official GitHub activity cards, technology stack, research interests, scientific results and project repositories intact.
- Retain the existing paths, 960×560 project cover dimensions and widths, and all reduced-motion/light/dark picture sources. The main hero is reduced to 1200×315 and centered at a maximum display width of 680 px on larger screens (GitHub responsive image sizing prevents overflow on narrow screens).
- Motion is illustrative; no image is a recording of an inference run, a benchmark or a market-data stream. The banner shows research domains rather than a claimed single integrated deployment.

## Instructions

See **CLAUDE.md** for the complete integration task. The supplied installer is offline, dry-run by default, and refuses to apply to the default branch or a dirty worktree. From the extracted package:

```sh
python3 install_covers.py --repo /path/to/KabNath
# After reviewing the output on a dedicated clean review branch:
python3 install_covers.py --repo /path/to/KabNath --apply
```

It updates only the 48 named WebP files, the 12 targeted image alt attributes and the main hero display width. No commit, publication, branch switch, dependency installation or other network action is performed by the script.

## Source and regeneration

The GitHub profile and the 11 project READMEs were consulted on 2026-12-21. The two description JSON files identify the sources and provide accessible English captions and French visual descriptions. The hero is an original rotating 3D network globe inspired by the reference supplied by the user, on a generated white and cyan wave backdrop. It illustrates three requested professional specialties and is animated through real continuous 3D rotation and light pulses without any reveal or vanish effect. The background PNG is bundled. The project illustrations were generated from original geometric artwork and do not contain external logos or screenshot assets. Bundled third-party fonts retain their licences.

Both renderers require Python 3.10+, Pillow with animated WebP support, NumPy and SciPy:

```sh
python3 -m pip install Pillow numpy scipy
python3 render_hero.py  # from the supplied source illustration
python3 render_motion.py
python3 build_package.py
```

To rebuild the animated hero, keep the hero-source directory alongside the scripts. The source PNG is the adapted wave backdrop. The 3D globe, text, and animation are rendered from code.

Keep the scripts and fonts together in a self-contained directory if preserving source in the profile repo. The existing profile asset generator must not accidentally regenerate the old hero/covers after these replacements. Update the README artwork credit to accurately attribute the new illustrations. No experimental dataset, model, code or research result is supplied or modified by this visual package.
