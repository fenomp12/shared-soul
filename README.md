<p align="center"><img src="icon.png" width="160" alt="A pixel heart wrapped in a chain"></p>

<h1 align="center">Shared Soul</h1>

<p align="center"><b>A co-op mod for Horizon where all players share the same health, hunger, inventory and more.</b><br>
<i>Multiple bodies. One soul.</i></p>

Shared Soul is a mod for [Horizon](https://github.com/horizon-rust/horizon), the Rust version of Minecraft: Java
Edition. It makes every player in the world share the same **health, hunger, inventory, armor, XP, status effects and
Ender Chest**.

If one player takes damage, everyone loses health. If one player picks up a diamond, it shows up in everyone's
inventory. If one player eats, everyone gets the food. And if one player dies, everyone dies. You all still walk
around, build and fight on your own.

Only the server or the person hosting the world installs it. Everyone else just joins.

## What is shared

| Shared by everyone | Still your own |
| --- | --- |
| Health and absorption | Position and movement |
| Hunger, saturation and exhaustion | Camera, sneaking, sprinting |
| Inventory, hotbar, armor and off hand | Selected hotbar slot |
| Item durability, names and enchantments | The item on your cursor and your crafting grid |
| Experience points and levels | Respawn point |
| Status effects | Game mode |
| Ender Chest | Dimension |
| Death and respawning | |

## How it plays

- Hits, heals and food add up across all players. Two people hurt at the same moment both count.
- One stack is one stack. When two players go for the last apple together, only one of them eats it.
- When someone dies, everyone dies. The shared inventory drops **once**, where the first player fell. As soon as
  anybody respawns, everybody does.
- A Totem of Undying in the off hand protects the whole group, and is used up for the whole group.
- Poison, regeneration and natural healing count once, however many of you there are. Being together is not a
  penalty, and it's not free healing either.
- The first player to join after installing gives the soul its starting inventory, health and levels. New players add
  what they were carrying; whatever doesn't fit lands at their feet.
- Leave and come back whenever you like. You return to the soul as it is now.
- `keep_inventory` works as usual. Creative players share too. Spectators are left out until they switch back.

## Installing

You need Horizon for Minecraft **26.4.1** (Nightly 2026-12-29 or newer).

1. Close the game and open the Horizon launcher's **Mods** page.
2. Search for *Shared Soul* and install it.
3. Choose **Build and play** and allow native mods when the launcher asks. The first build downloads Horizon's build
   tools, so it takes a few minutes.

**Don't skip the build.** Shared Soul is a native mod, so it only runs in a game the launcher built with it. Copying
the `.hmod` into `horizon-mods` does nothing. If you install it by hand, it goes in `horizon-native-mods`, and you
still need to turn it on and build.

The launcher may mention that the mod can add blocks and items. Horizon shows that line for every native mod; this one
adds nothing to your world.

Then host as you normally would: open your world to LAN and let your friends join. They don't need the mod.

**On a dedicated server**, put the `.hmod` project in a folder and build a server engine with it:

```sh
horizon-launcher native-build FOLDER --server-output DIR --version TAG --trust-native-code
horizon-server --dir SERVER config set engine.path=/absolute/path/to/DIR/horizon-engine
horizon-server --dir SERVER restart
```

On Windows the engine is `horizon-engine.exe`. Horizon's
[server export guide](https://github.com/horizon-rust/horizon/blob/main/docs/modding/src/how-to/native-mods/12-standalone-server-export.md)
has the details.

> **Back up your world first.** Joining merges everyone's inventories, and that can't be undone.

## Performance

The mod listens for things that change instead of comparing every inventory every tick. Walking and looking around
never touch it, and only the slots that changed are written. A light check every half second catches what the game
doesn't announce, such as exhaustion.

Time spent in the sharing logic per tick, out of the 50,000 µs a tick has:

| Players | Nobody doing anything | Everyone moving items every single tick |
| ---: | ---: | ---: |
| 2 | 0.1 µs | 1 µs |
| 10 | 0.3 µs | 9 µs |
| 50 | 2 µs | 61 µs |

Measured on a desktop PC with `cargo test --release -- --ignored --nocapture tick_cost`. It leaves out the game's own
work of reading and writing players.

## Good to know

- The total score shown on the death screen isn't shared. Horizon has no way for a mod to set it. Levels and points
  are.
- Items on your cursor or in the 2×2 crafting grid belong to you until you put them back.
- Uninstalling leaves every player with a copy of the shared inventory. Reinstalling brings back the soul as it was
  when you removed the mod.
- Horizon's optional duplicate tracking (`[antidupe]` in `server.toml`, off by default) expects each item to have one
  owner. Leave it off with this mod.
- Mods that manage player inventories themselves, such as per-world inventories, will fight over them with this one.

Found a bug? [Open an issue](https://github.com/fenomp12/shared-soul/issues) with your Horizon version and what each
player was doing at the time.

## Building

You need Rust and Horizon's mod tool:

```sh
cargo install --locked --git https://github.com/horizon-rust/horizon --rev fbf1ec3bd1fa6b7749fb4e9c66f58f94a2e6c5b6 cargo-horizon-mod
cargo horizon-mod check
cargo test
python tools/release.py
```

The last command builds the package and everything a release needs into `dist/`. [RELEASING.md](RELEASING.md) covers
the rest.

| Path | What's in it |
| --- | --- |
| `src/lib.rs` | The game events the mod listens to |
| `src/core/` | The sharing rules, with no game code in them, and their tests |
| `src/world.rs` | Reading and writing players through Horizon's API |
| `src/save.rs` | Keeping the soul in the world save |

## License

[MIT](LICENSE). Not affiliated with Mojang, Microsoft or the Horizon project.
