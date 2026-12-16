# Restore laptop sound after disconnecting a monitor

**Fictional work sample · Standard package · Ubuntu desktop**

> Yesterday I used a monitor with built-in speakers. Today the monitor is unplugged. My headphones work, but the laptop speakers are silent.

## Assessment

Start with the output selection. Working headphones suggest the laptop can play audio through at least one route. They tell us little about the built-in speakers. A muted speaker output or a headset still detected after unplugging could also explain the symptom.

## Try one change at a time

Keep the monitor disconnected and unplug the headphones. Use a familiar local audio file throughout. Start at low volume.

| Check | What to do | How to read the result |
|---|---|---|
| Record the starting point | Open Sound in Settings. Note the selected output, volume and mute state. | If built-in speakers are absent from the output list, skip to the follow-up below. |
| Select the speakers | If another device is selected, choose the built-in speakers. Play the file. | If sound returns, pause playback and repeat once. Leave the working output selected. |
| Check mute and volume | If muted, unmute at low volume. If the level is zero, raise it slightly. Replay the file after each change. | If sound returns, record which change worked and stop. |
| Compare applications | Play the same file in a second installed player if available. | If only one player works, inspect the silent player’s mute and volume controls before changing system settings again. |

## Success check

Close and reopen the player. Confirm that the file plays through the laptop speakers with the monitor and headphones disconnected.

## Undo and follow-up

If the changes did not help, restore the recorded volume, mute state and original output where available. An unplugged monitor may only appear again when connected.

If the speakers are missing or both players remain silent, send the Ubuntu version, output names, and what changes in that list when you plug and unplug the headphones. Leave out account names and device serial numbers. No driver changes or remote access are needed for these checks.

**Outcome pending.** This example demonstrates the written plan. No repair has been tested or claimed.
