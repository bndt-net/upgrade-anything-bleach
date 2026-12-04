# To test: ODM gear (Upgrade Arsenal) — auto refuel, grapple control, 3D item model

Nothing below has been played; only the self-test and offline renders cover it. It needs an Upgrade Arsenal 1.5.0 jar that contains commit `89e191d` (the 04:28 `upgradearsenal-1.5.0-bleach.jar`, or the 03:33 jar already in the test instance).

Setup for every section, in a flat open area with a few tall towers or trees:

- `/give @s upgradearsenal:odm_gear`, `/give @s upgradearsenal:ultrahard_blade`, `/give @s upgradearsenal:gas_canister 4`
- Wear the gear in the leg slot and hold the blade. Right-click fires a hook at what you aim at (about 36 blocks); right-click again for the second wire. Sneak lets go.

## 1. Grapple control: the winch slows near the anchor

- Hook a wall or tower top about 30 blocks away and touch no movement key.
- Expect: you are pulled in at a steady pace, clearly slower over the last few blocks, and you arrive gently instead of slamming into the block or shooting past it.
- Do it again holding W.
- Expect: full power, clearly faster, with no slowing at the end (this is the old behaviour, now on W).
- Failure: no difference between W and no key, bouncing back and forth at the anchor, hanging in the air short of the anchor, or being pulled so slowly that you sink to the ground on a long wire.

## 2. Grapple control: you fly where you look

- While being reeled in, turn the camera to one side of the anchor (no keys, then also with W).
- Expect: your flight bends toward where you look, smoothly, without losing speed. Looking straight back does nothing (no sudden stop or reversal).
- Hold A or D while hooked.
- Expect: you swing around the anchor, a bit more strongly than before.
- Hold S while hooked.
- Expect: unchanged from before: the winch is off, the line pays out and you swing like a pendulum; the camera does not steer.
- Failure: jerky or snapping turns, the camera fighting you, speed draining away while steering, or S no longer giving a free swing.

## 3. Flying on after letting go

- Reel in fast (W), press Sneak to let go in mid-air, then look left or right and try W, A, D.
- Expect: for a moment you keep your speed and can curve the flight sideways toward where you look; W, A and D nudge you a little more than before. You cannot climb by looking up.
- Failure: dropping like a stone the moment you let go, or being able to fly on forever or gain height.

## 4. Auto refuel

- Survival mode. Take a nearly empty gear: `/give @s upgradearsenal:odm_gear[minecraft:damage=1195]`. Keep gas canisters anywhere in the inventory (not on the hotbar is fine).
- Fire a hook.
- Expect: the hook fires, the tank is full again, exactly one canister is gone, you hear a bottle sound, see a puff of gas at the hip and read "Fresh gas canister (N left)" above the hotbar.
- Empty a full tank by flying (about 30 seconds of reeling, or Jump in the air for gas bursts) with canisters in the inventory.
- Expect: the swap happens by itself in mid-flight and the wires do not drop.
- With no canister left: "Out of gas", the wires let go, as before. Fall damage returns.
- Creative mode: the tank refills but no canister is used up.
- Failure: a canister eaten while the tank still has gas, more than one canister per refill, the wires dropping although a canister was there, or no refill at all.

## 5. The 3D item model

- Hold the gear in the main hand, then the off hand, in first and third person (F5). Drop it on the ground (Q). Put it in an item frame, and on a shelf if the pack has one.
- Expect: a small 3D rig: leather belt with a brass buckle, a dark winch at the back, two hook launchers, two steel blade boxes and two grey gas cylinders. Readable size, not inside the arm, not covering the screen in first person, upright and centred in the frame.
- In the inventory and hotbar it is still the old flat icon (intended), and the gas bar still shows under it.
- Worn on the legs it looks as before (that model was not changed).
- Failure: a black-and-purple cube, missing or flickering faces, a giant or tiny model, it facing backwards or upside down in the hand or frame, or the off-hand copy not mirrored.

## 6. Tooltip and guide page

- Hover the gear in the inventory; open the guide's "ODM gear" page (Titans chapter).
- Expect: both mention W for full power, S for letting the line out, flying where you look, and a canister being swapped in when the tank is empty.
- Known and not from this work: the tooltip says 36 blocks, the guide page says 40.
