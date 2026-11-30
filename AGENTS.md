# AGENTS.md

## Goal
Implement a CLI progress bar python library with Cyberpunk 2077 quick hack upload style.

## Note
the code is expected to contain two parts: a self-contained (not via `pip install`) python library, and a demo file, as concise as possible, which demostrate how to use the library.

the results should be verifyable via `python demo.py`.

## Example:

```bash
   _   ┌━━━━━━━─────────────────────────────────────────────────────┐
  /!\  │ SHORT CIRCUIT                                         │≡≡≡ │
  ‾‾‾  └────────────────────────────────────────────────────────────┘
         CURRENT PROGRESS 11%                  CONNECTION 155.608.887
```

in your implementation, please replace the "SHORT CIRCUIT" with the event name passed into the library, and also the progress bar, progress text, and the connection address (with the real address of user's main network card).

The `!` symbol still seems a little off, you can replace it with a nicer one if you like. (it's not necessarily a `!` marker, but please make sure it looks Cyberpunk!)

The color could be red (default), dark blue (Johny style), or Cyan (new in 2.5), or yellow, or custom, based on user's choice.

When complete, replace the EVENT NAME with COMPLETED or FAILED.

The icon at the left should be configurable, through a numpy array.

The progress bar need to be centered.
