# Releasing

`python tools/release.py` builds and checks the package, then writes this to `dist/`:

| File | Goes to |
| --- | --- |
| `shared_soul-<version>.hmod` | The GitHub release, as an asset |
| `SHA256SUMS` | The GitHub release, as an asset |
| `release-notes.md` | The text of the GitHub release |
| `catalog/mods/shared_soul.toml` | `mods/` in horizon-mods |
| `catalog/icons/shared_soul.png` | `icons/` in horizon-mods |
| `pull-request.md` | The text of the horizon-mods pull request |

The catalog pins the SHA-256 of the file, so upload exactly the file in `dist/`. If you build again, use the new
files everywhere.

## A new version

1. Raise `version` in both `horizon-mod.toml` and `Cargo.toml`, and add a section to `CHANGELOG.md`.
2. Run `cargo test` and `python tools/release.py`.
3. Commit, tag `v<version>` and push both.
4. Create the GitHub release for that tag with the assets above.
5. In your fork of [horizon-mods](https://github.com/horizon-rust/horizon-mods), copy the new `[[versions]]` block
   to the top of the versions in `mods/shared_soul.toml`. Keep the older ones. Open a pull request with the release
   link in its description.

The **Release** workflow does steps 2 and 4 on GitHub instead, and leaves the release as a draft to look over. Take
the catalog files from the run's `dist` artifact then, since they carry the hash of the file built there.

## A new Horizon version

`cargo horizon-mod update` moves the pin to the current Nightly. Run the checks again and release a new version.
