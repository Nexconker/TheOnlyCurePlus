# Changelog

## 3.6.0

- Every prosthesis has a new model: 5 arm bases, 7 attachments and 4 legs, with new textures and icons. Slimmer limbs that follow
  the body. A prosthesis for a missing hand is now only the hand and a slim cuff. Same items, recipes and stats: what you
  already wear changes its look by itself.
- Shoes on prosthetic feet (mechanical, medical and cybernetic legs). Right click the leg to show the shoe or the prosthetic
  foot. The peg leg has no foot.
- Fixed: shorts and long shorts were cut short above the stump.
- Stickers can also go on the shin or the thigh of peg, medical and cybernetic legs. Arm stickers now keep their size on every
  level (hand, forearm, whole arm).
- Multiplayer: paint, stickers, signatures and the shoe / foot choice of a prosthesis somebody is already wearing are sent to
  the other players right away.
- Immersive Snow: no more snow on a limb that is not there.
- Two sandbox options for servers with a realistic 1993 setting, both on by default. Turned off, the recipes disappear from the
  crafting menu and the server refuses them. Pieces that already exist keep working.
  - `CyberProstheses`: cybernetic arms, hands and legs.
  - `ChainsawProsthesis`: the chainsaw attachment for a prosthetic arm.
- Fixed: after dying in singleplayer, the data of the dead character stayed in memory until the new one had its own.
- Fixed: cutting a limb of somebody who is not infected could be reported as a lost cause.
- Fixed: in split screen, the second player changed the crutch and crawling state of the first one.
- Smaller download: models and animations are compressed without loss.
- Tomb's Player Body add-on 1.3.0: every new prosthesis refitted to that body.
- New cover, Workshop images and guide pictures.
- Tools: `lowpoly_arms.py`, `lowpoly_legs.py`, `make_leg_wear.py`, `xz_pack.py`, `png_pack.py`, `test_leg_wear.py`.

## 3.5.0

- Stickers and signatures. Right click a base or a prosthetic leg > Decorate.
  - 10 stickers, one at a time. Sticker sheets (10 uses) are found in schools, children's rooms and toy shops, or made from
    2 sheets of paper, tape or glue, scissors and something to write with.
  - Up to 8 signatures with a short text, read in the tooltip of the piece. Needs a pen, pencil, marker or crayon.
  - Multiplayer: right click another player to sign the prosthesis they wear. The server checks distance, pen and text.
- Severed limbs can be cooked and eaten, or butchered with a sharp knife or a cleaver into human meat (1 to 7 pieces), which
  works in stews and other dishes. They have cooked, burnt and rotten looks.
  - Unhappiness and stress, less each time until you get used to it.
  - A limb cut off with the infection in it stays infected, and so do its meat and any dish made with it. A whole raw portion
    infects with an 80 % chance, cooked 5 %. That infection is not cured by amputating.
  - Sandbox: `Cannibalism` (on).
- Prosthetic legs for a thigh stump: the top was reshaped from the real mesh of the body, standing, walking and running. It
  follows the hip with a tilted brim and a padded liner, no longer sticks out on the inner side and never crosses to the
  other leg. Same for the Tomb's Player Body add-on.
- Crutch: with healthy legs, or a leg prosthesis you are used to, the character leans on it instead of carrying it like a
  weapon. No change in speed, stamina, wear, running or sprinting.
- The prosthesis workbench is also in the Build menu (Furniture). The crafting recipe stays.
- Tools: `measure_thigh.py`, `check_thigh_fit.py`, `make_decor_decals.py`, `make_350_assets.py`, `test_350.py`.

## 3.4.0

- Rehabilitation. A new prosthesis is clumsy at first and gets better with use. Each limb has its own percentage, shown in
  the health panel.
  - Arms: actions up to 25 % slower and melee attacks up to 15 % slower at 0 %, nothing at 100 %.
  - Legs: under 25 % you limp and cannot run (a crutch helps), under 60 % you run but do not sprint.
  - Wearing the prosthesis while awake takes about a week; better tiers are learnt a little faster.
  - "Rehabilitation exercises" in the health panel: every 6 hours, costs stamina, hurts a little, gives XP for that side.
    Three sessions a day halve the time. Without a prosthesis they prepare the stump up to 30 %.
  - Amputating the same limb higher up keeps half of the progress. Healed amputations of existing saves and amputee traits
    start at 100 %.
  - Sandbox: `RehabDays` (7; 0 turns it off). API: `TOC_Compat.getRehab(player, limbName)`.
- Crutch, second part.
  - It stays planted when turning on the spot, aiming, walking while aiming and attacking with the other hand (one-handed
    weapons, knives and handguns). Before, it was lifted off the ground.
  - Its own attack: a short jab, and a downward one for zombies on the ground, without swinging it around.
  - New model for the crutch: aluminium tubes, adjustment holes, wing nuts, foam pads and a rubber tip. New icon.
- Improvised crutch: 2 branches, long sticks or saplings and 2 ripped sheets, no tools and no skill. 15 % slower, more
  tiring, and it wears out as you walk (about 2 minutes per point, 10 points). Repaired with rags, tape or glue.
- Tools: `make_crutch_combat.py`, `preview_crutch_combat.py`, `check_crutch_combat.py`, `make_rehab_nodes.py`, `test_rehab.py`.

## 3.3.13

- The download is about four times smaller, and models load about twice as fast.
  - Prosthesis models are simplified with a maximum error of 0.5 mm (1 mm for the ones on the ground). The vertices that
    stay keep their exact position, texture coordinates, normal and bone weight.
  - The walk animation every garment file carried is gone: the game never uses it for clothes.
  - The one-piece arms from before 3.3 use the models of the modular bases. They only exist until the save is converted.
- A useful crutch.
  - The character leans on it: tip on the ground, pad under the arm, in step with the bad leg, in either hand and also when
    standing still. Until now it was carried across the chest like a bat and never touched the ground.
  - With a broken or badly hurt leg, a crutch in either hand turns the heavy limp into a light one: about twice as fast and
    no stamina cost. With a peg, mechanical or cyber leg on one side and the other leg hurt it helps too. On a bad break
    you cannot run while leaning on it. The character says once per injury that a crutch would help.
  - With a leg missing, walking on a crutch is 75 % faster than before and tires you half as fast.
  - Heavy load, exhaustion and cold slow you down on a crutch as they do when walking.
  - Sandbox: `CrutchHelpsInjuredLeg` (on) and `CrutchSpeed` (50-150 %).
- Multiplayer: the crutch and crawling animations are shared with the other players through the game's own variable sync.
  Before, others saw an amputee on a crutch or on the ground walking normally.
- TombBody fit 1.2.1: the same smaller models.
- Tools: `slim_models.py` (run it after the model generators), `make_crutch_anims.py`, `test_crutch.py`, and `sim_anim.py` /
  `preview_crutch.py`, which draw the character moving with the game's own clips, speed and clothes rules.

## 3.3.12

- Stumps respect clothing. T-shirts, shirts, tights and underwear are painted on the body in this game; the old stump hid
  the whole arm of the body from the neck down and drew a bare one instead, so any shirt lost its sleeve and shoulder and
  a white bra strap showed. Now the body itself is cut exactly at the amputation, with its own skin, clothes, blood and
  tattoos, and the stump is only the last 2 cm. Works with every combination of amputations.
  - `StumpLook.lua` picks the look for what each character wears: cut body, a mask combined with the vest / dungarees /
    bowling shirt on top, or the full stump inside a jacket sleeve. Only the look changes, never the worn item.
  - Clothing mods: the XML of each modded garment is read in the game to know which body masks it brings.
  - Tomb's Player Body and other body textures show through as they are (TombBody fit 1.2.0 has the new tips).
  - The tip of a hand or foot stump no longer swings with the hand that is not there.
- Prosthetic arms under ponchos, football jerseys, sweater vests and rolled-up sleeves are drawn whole again.
- Surgery finds supplies on the floor and in nearby furniture, not only in the inventory and bags (GitHub #1, hwikuro).
- Recipes show their names instead of `Craft_Tourniquet_Arm` in all languages (GitHub #3 and PR #4, jiratb).
- Unequipping an item that no longer exists does not raise an error on servers (GitHub #9, jorgeperse).
- Tools: `make_stump_look.py` (masks, tips, looks), `sim_clothes.py` (draws outfits with the game's own mask rules) and
  `test_stump_look.py` (thousands of random outfits of vanilla and installed clothing mods).

## 3.3.11

- Build 42.23, multiplayer: no prosthesis could be put on. `ProsthesisHandler.Validate` asked `getPlayer()`, which is nil
  on a server, so the server rejected the action. It now checks the character doing the action. Found by s0muchm0tta and
  medrawr; MrFuFu's unofficial "Multiplayer Prosthesis Fix" add-on is no longer needed (and does no harm if kept).
- Build 42.23, singleplayer too: "install on the other side" left the prosthesis marked as worn in the health panel while
  it stayed in the inventory. The game's `ISClothingExtraAction:complete` now calls `isValid` again and rejected the
  stump variant TOC+ asked for. The game does the swap first now; the fit to the stump and the saved state come after.
- Characters left in that state are repaired after a few seconds (`ProsthesisResync`).
- The server works out the amputation cache when it is still empty (just started) instead of rejecting prostheses.
- A player who dies missing a leg, with no prosthesis on it, rises as a crawling zombie. Player zombies already walking
  around without a leg start crawling too. Sandbox option "Zombies that lose a leg become crawlers".
- Zombies that lose a leg can no longer stand up again (`setCanWalk(false)`).
- Workbench: the first button also fits legs, and "remove" takes them off. They were listed but could only be painted.
- `tools/test_prosthesis_mp.py`: runs the game's own wear actions against the mod, as singleplayer and as a server.

## 3.3.10

- The mod vanished from the list when the mod manager's auto-sort was used (Workshop, Piranha). `mod.info` had
  `loadModAfter=FancyHandwork,BrutalHandwork,TwoWeaponsOnBackRework`; the vanilla `ModLoadOrderPanel:autoSort` puts
  every `loadModAfter` id into the order even when that mod is not installed, and the missing entries leave holes that
  cut the list short. The line is gone (none of those mods exist for Build 42).
- Carry weight: with another mod that also adjusts `maxWeightDelta` (Survivor PDA), each hour TOC+ took the other mod's
  value as a new base and applied its -20% per missing hand again, so capacity sank to 1 (Workshop, 12-oz.Mouse). Now only
  the change of factor is applied, when a prosthesis comes off or goes on, and it is never re-asserted. Values below 0.4
  (only possible through that bug) are rebuilt from the Strong/Stout/Weak/Feeble traits.
- Arm prostheses were invisible from the elbow down under the football jersey (short sleeves): `JERSEY` no longer
  switches the prosthesis to its "under the sleeve" model.
- Viewpoint: the workbench model pack is also registered with a literal `Viewpoint.ModelPacks.register(...)` call, which
  newer Viewpoint versions look for when they read the mods' Lua.
- The Simple Wood Saw (`Base.CrudeSaw`) can amputate (crude tier).

## 3.3.9

- Stumps no longer have a `BloodLocation` (`TOC_amputation_items.txt`): blood landed on the stump item, which cannot be
  taken off, while the skin stayed clean, so the game never offered "Wash yourself". Old blood on worn stumps is cleaned
  automatically (server in MP, locally in SP), and washing yourself also cleans them.

## 3.3.8

- Multiplayer: the cybernetic +1 Strength flickered (the server owns XP and kept resetting a level raised with
  `LevelPerk` on the client). It is now granted as Strength XP worth one level (`addXpNoMultiplier`), on the server in
  MP and locally in SP, and exactly that XP is removed when the frame comes off. The amount lives in the TOC data
  (`plus().cyberStrXp`); levels given by older versions are removed once. `CyberStrength.lua` moved to `shared/`.
- Multiplayer: putting on or taking off a prosthesis finishes on the server, which now sends the cache to the client;
  a leg prosthesis that is no longer worn is unregistered (you could take the legs off and keep walking).
- Washing yourself also cleans blood and dirt from the stumps (`StumpWash.lua`).

## 3.3.7

- Build 42.22: `ISReloadWeaponAction` counts ammo inside belts and bags but only takes rounds from the main inventory, so
  `ammoCount` stays nil and vanilla `update()` errors every tick. It is a base-game bug, but our XP wrapper put TOC+ in
  the stack trace; the wrapper now skips vanilla `update()` (progress bar only) when `ammoCount` is nil.
- Infection symptoms only show while the infection level is rising (vaccine mods can hold it above 0).
- Multiplayer: the bayonet's visual pistol copy is removed by the server (`RemovePistolVisual`); a client-side removal
  trips the anticheat ("SyncItemDelete: no capability").
- TombBody fit 1.1.1: no longer lists Tomb's texture packs in `loadModAfter`.

## 3.3.6

- Fixed: the cybernetic frame's +1 Strength was given with `LevelPerk`, which adds no XP. After a few lazy days the game's
  own XP check (`XpUpdate.checkForLosingLevel`) removed that level, the mod still counted it as given, and taking the arm
  off then removed a second, real level. The bonus is now re-checked against the XP-backed level and re-applied.
- Multiplayer: old 3.2 arm prostheses are converted on the server (`ConvertOldProstheses`). Converting on the client made
  parts the server never had: they vanished on reconnect and the conversion repeated on every load.
- Multiplayer: the unused legacy amputation command (no saw, no roll) is admin-only; the "damage while cutting" and
  "botched surgery" commands on another player are rate-limited.

## 3.3.5

- Fixed: two cybernetic (or any modular) arms could stop counting as hands ("can't use two-handed weapons with two
  cybernetic arms"). The worn bases and attachments are compared with the saved data every few seconds and re-registered
  (`ProsthesisResync.lua`). Installing a spare attachment on the other arm no longer clears the first arm's attachment,
  and the "install on the other arm" option now checks the attachment rules (base, metal, tier).
- Fixed: amputating one bitten limb cured the infection even with a second bite on a limb you kept.
- Fixed: surgery picked the weakest disinfectant first and could use up the only alcohol bandage as disinfectant; items
  in bags are found too. Antibiotics now count against sepsis (B42 keeps their effect on the character).
- Fixed: hotbar attach/detach and equip actions no longer replace the Build 42 animation-driven timing for everyone.
- Fixed: equipping was never blocked for a character without amputations (stale cache after death).
- Fixed: infection symptoms no longer show when another mod (vaccines) halts the infection at 0.
- Multiplayer: admin-only relay commands now check the role's capability; the server ignores player data sent through
  global ModData; surgery requires a saw on the server; wound cleaning, surgery prep and chainsaw refuelling consume
  the item on the server; the carry penalty no longer stacks; a prosthesis swapped by the server no longer errors in the
  client and cancels the action queue; healed stumps, rings and watches are sent with `sendClothing`.
- Compatibility: other mods' `getDamagedParts` additions are kept; NPC characters from other mods are skipped by the
  time and XP hooks.

## 3.3.2 - 3.3.4

- No running or sprinting on a crutch; the second prosthesis of a pair goes to the free side; paint and stump cleaning
  work in multiplayer; "Set up the workbench here"; `TOC.ProsthesisWearMultiplier`; negative carry weight fixed;
  less network traffic while looting.

## 3.3.1

- Fixed (multiplayer): the chainsaw and bayonet attachments kept retrying the equip animation and never worked
  (Workshop report). In Build 42 only the server creates items and equips them (`ISEquipWeaponAction:complete` runs
  there); the mounted weapon was created on the client, so the server never had it. The client now asks the server
  (`ServerItemsCommands.MountWeapon` / `UnmountWeapon`), which checks the worn attachment, creates the weapon, puts it in
  the right hand and calls `sendEquip`.
- Fixed (multiplayer): a mounted attachment did not reach the client (the server set it in `ISWearClothing:complete`
  without `apply()`), so bases counted as having no hand: no grip, no two-handed weapons. `Modular.SetupHead` now
  applies on the server.
- Fixed: if the saved state lost the right-arm base, the chainsaw/bayonet retried every 3 s. The worn base is registered
  again; if that fails it stops retrying for a while.
- Fixed: error with NPC mods (Knox Event Expanded NPC): `SharedIgnoredActions.lua` assumed every character has TOC+ data
  (reported by ShOvEl42).
- New: Merle's bayonet can use one-handed pistols and revolvers. In singleplayer the pistol shows in the left hand
  (`TOC.PistolVisual`, the real gun stays in the right hand with an invisible model) and the blade stays on the right;
  in multiplayer the pistol shows in the right hand. Rifles and shotguns still need a real hand.
- New: interactive Player Guide (`docs/TOCPlus_Guide.pdf`) linked from the Workshop description.

## 3.3.0

- New: modular arm prostheses. An arm prosthesis is now a base (`toc:ArmProst_X`, one model per amputation level) and
  an attachment (`toc:ArmHead_X`) that can be swapped without taking the base off. 5 bases (wooden, scrap, mechanical
  frame, medical, cybernetic) and 7 attachments (wooden knob, hook, mechanical, medical and cybernetic hands, chainsaw,
  bayonet). Stats come from the pair (`StaticData.CombineTier`). Some pairs do not fit: the chainsaw needs a metal base,
  the mechanical and medical hands do not go on wood, the cybernetic hand needs a tier 3 base or better. A base with no
  attachment cannot hold anything ("I need something to hold it with"). Worn 3.2 arms convert into the matching base
  and attachment on first load, keeping their condition.
- New: cybernetic tier (tier 5): frame, hand and leg in a plated sci-fi style, hard to craft (Welding 7, Electrical
  6-7, Mechanics 5-6 and rare electronics). The frame gives +1 Strength while worn (`TOC/Plus/CyberStrength.lua`, one
  point even with two arms, synced with `SyncXp`); the leg has `RunSpeedModifier` 1.1.
- New: prosthesis workbench (`TOC.ProsthesisWorkbench`, Carpentry 3), placeable furniture with its own tiles
  (`TOCPlus_bench.pack`, tiledef 7317) and 3D model, plus a Viewpoint model pack (`media/viewpoint/tocplus_bench`). Its
  window lists bases, attachments and legs, shows the character in 3D and compares stats with icons and bars.
- New: paint prostheses at the workbench with a vanilla paint can and a paintbrush: 10 colours as clothing texture
  choices (bases, attachments and legs); scrape to get the original finish back.
- New: rebuilt peg, mechanical (hollow frame) and medical (thicker fairing) legs; the knee blends with the thigh.
- New: `TOC_Compat.RegisterBase` / `RegisterHead` for third-party prostheses ([API_MODULAR.md](API_MODULAR.md)).
- Fixed: prosthetic hands sized to the character's hands, wrists no longer twist in some animations (also with the
  TombBody add-on), hands no longer curve inwards when gripping.
- Fixed: attacks while crawling never hit (the animation had no `AttackCollisionCheck`).
- Fixed: elbow pads, knee pads, watches and other items could be worn on an amputated limb and floated (Build 42 body
  locations are `base:<id>`; `StaticData.GetAffectedLimb`).
- Fixed: the wear menu offers only the amputated side when the other limb is intact.
- Fixed: a worn prosthetic leg whose saved state was lost is registered again instead of forcing you to crawl.
- TombBody fit add-on 1.1.0: modular arms and the new legs refitted to Tomb's body; female models.

## 3.2.0

- New: the mechanical and medical hands close when gripping (a Workshop request). The palm follows the hand bone,
  the fingers `Bip01_X_Finger1` and the thumb `Bip01_X_Finger0`, like the vanilla hand. Measured in the game's clips,
  `Finger1` always rotates around its own local Y axis (34-77° when gripping), so the knuckles sit exactly on that line
  and the fingers turn on them without leaving the palm; the thumb grows from a ball centred on its pivot. The wrist is
  a ball joint: centred on the real pivot for forearm and upper-arm amputations, next to the cuff for the wrist level.
  Fingers have a relaxed curl, so a grip makes a fist around the handle. Rebuilt in the TombBody add-on too.
- New: no more "ghost hand" (a Workshop report: painkillers taken with the amputated left hand). One-handed actions
  (pills, drinking, smoking, eating, the spoon and plate ones, reading a book, pouring, opening cans and bottles,
  rolling dice, painting) get mirrored animations: `tools/make_mirror_anims.py` mirrors the vanilla clips left/right
  (exactly, from the bind skeleton, with the held item bones swapped) into `media/anims_X/Bob/TOC_Mirror_*` and copies
  their animation nodes with one extra condition, `TOC_NoHandL` / `TOC_NoHandR`. Every sibling node of the same action
  is copied too, so the game's choice between them is unchanged. `TOC/Plus/GhostHand.lua` sets the variable when one
  hand is missing (amputated and without a gripping prosthesis; hooks, the wooden hand and weapon arms do not grip) and
  moves the action's item to the hand that exists. Other players' amputations are read from their worn items, so it
  also works for them in multiplayer.
- New: Merle-style bayonet arm (`TOC.Prost_KnifeArm_R`, right arm only, Welding 2: a knife, scrap metal, leather strips
  and duct tape). A makeshift scrap-metal sleeve with a bayonet in line with the forearm; its own models per amputation
  level (leather bracer, socket and shell, or full arm with elbow hinge), rusty texture. While worn the right hand holds
  `TOC.MountedBlade`, an invisible one-handed knife (stab animations, hunting-knife stats with a bit more reach); the
  arm wears out with use. Text in the 11 languages.

## 3.1.2

- Fixed: amputations made more than an hour after loading did not heal and could not turn septic until the game was
  reloaded (reported by Blakurion). The hourly update removed itself from `EveryHours` when no limb was cut, and only
  loading the character added it back; it now stays registered and does nothing while no limb is cut.
- Fixed: sprinting and running on a crutch, crawling or on a peg leg. The game rewrites the "can't sprint" flag every
  update from the moodles, and TOC+ only set it every 10 frames, so holding the key sprinted in between; it is now set
  every frame.
- Fixed: the saw sound of an amputation could loop forever when the action was removed from the queue without being
  stopped (another mod clearing the queue). A watchdog stops it once no amputation is running. The sounds are now
  named `TOC_Amputation` / `TOC_Cauterization` instead of the generic `Amputation` / `Cauterization`.
- New: improvised tourniquets. Arm (2 strips) or leg (3 strips) from ripped sheets, denim or leather strips, or from a
  belt, plus a stick, twigs, a pencil or a spoon as windlass. Hand-crafted, no recipe to learn, Doctor XP. The surgery
  window's "no tourniquet" warning now says how to make one.
- New sandbox option `HideAmputeeTraits` (off by default): the amputee traits do not appear in character creation.
  Characters that already have them keep them.
- New language: Brazilian Portuguese (PTBR), machine-assisted.
- Fixed: the three stamina sandbox options showed "( )" instead of "(%)" in several languages; written as `%%`, as
  the game does.
- The Workshop description now says it plainly: TOC+ is standalone and must not be enabled with the original The Only
  Cure.

## 3.1.1

- New: optional add-on "The Only Cure+ - TombBody fit" (mod id `TheOnlyCurePlusTombBody`), in the same Workshop item and
  made with Tomb's permission. For Tomb's Player Body: stumps cut from Tomb's body, so hips and shoulders match it,
  textured with the player's own body texture (Tomb's normal, DOLL or NUDE), and every prosthesis rebuilt on Tomb's
  measurements (the body is 2-8 mm slimmer than vanilla; the parts that replace the limb keep the vanilla centre line so
  the elbow hinge and the hand line up). Load it after The Only Cure+ and Tomb's Player Body.
- Fixed: saves did not load with mods that write item references as `base.X` in lower case (reported with Medieval
  Makeshiftery and Vanilla Outfits Expanded). The sound script inherited from the original TOC declared
  `module base`; that created a separate lower-case module, and `ScriptManager.getModule` resolved every `base.X` of
  the other mod there instead of falling back to `Base`, so their items were "not found". It is `module Base` now.
- Fixed: if another body-slot mod rebuilds the "Human" body location group after TOC+ and drops our locations, they
  are added back on `OnGameBoot` / `OnInitWorld` with their "under clothing" relations, instead of leaving TOC+ items
  without a location.
- Fixed: under a prosthesis for a missing hand, a flap of skin poked out between the cuff and the wrist unit. The hand
  stump reached the start of the palm, past the narrow end of the cuff; hand stumps now also have the trimmed
  "with prosthesis" model (cut inside the cuff), like the forearm and upper-arm ones.
- Fixed: walking on a crutch (and crawling) drained stamina per rendered frame, so at 144 FPS a character was tired
  after 7-10 steps and at 60 FPS after ~17 seconds. Stamina now drains per real second while moving: with the defaults,
  tired after about a minute on a crutch and about 40 seconds crawling.
- New sandbox options: `CrutchStaminaDrain` and `CrawlStaminaDrain` (0-300 %, default 100) and
  `AmputeeTraitStaminaDrain` (default 50 %): characters who start with a leg amputee trait already know how to use
  crutches and spend half as much.

## 3.1.0

- New: Ash-style chainsaw arm (`TOC.Prost_ChainsawArm_R`, right arm only). The vanilla `Chainsaw.X` mesh (no
  item uses it in 42.21) without its handles, bolted to the stump with the bar in line with the forearm; its own
  models for hand amputations (leather bracer with steel splints) and forearm amputations (socket and steel shell).
- While worn, the right hand holds `TOC.MountedChainsaw`, a one-handed weapon with an invisible model, so the left
  hand stays free. Engine started with the pull cord (Mechanics helps), 0.5 L petrol tank in the prosthesis's mod
  data, refuel from any petrol container, noise that draws zombies. Off, it is a heavy club.
- Synthesized engine sounds (`tools/make_chainsaw_sounds.py`); recipe at Welding 5 / Mechanics 4; repairs; icon;
  text in the 10 languages.
- Fixed: console errors with Bandits. Its NPCs (IsoZombie) fire `OnEquipPrimary/Secondary` and `GuardEquip` called
  `isLocalPlayer()` on them; every hook that takes a character now checks `instanceof(x, "IsoPlayer")` first.
- Fixed: glass shards and cuts on an amputated limb came back in multiplayer. The client cleaned them but the server
  sanitizer only cleared bites, so the server pushed the wound back. Both now use `TOC/Plus/CutLimbHeal`. Also
  removed `setBurned(false)`: in Build 42 `setBurned()` takes no argument and rolls a new burn.
- Fixed: a character created with a leg amputee trait could not move. Leg traits now give a crutch, and one leg
  without a crutch crawls instead of freezing in place.
- Fixed: prostheses from recipes and loot are left-side items and could not be worn on a right stump. They now go on
  the amputated side automatically (`ProsthesisHandler.ResolveSide`).
- Fixed: a dark stripe around the shoulder after an arm amputation. The arm mask hides everything from the neck to
  the hand, and the original FBX stumps rebuilt the shoulder with their own mesh and normals. Arm stumps are now cut
  from the vanilla body (`tools/make_arm_stumps.py`): exactly the faces the mask hides, with the body's normals and
  the same body-copy textures as the leg stumps. Women get their own stump textures on arms. Old FBX stumps removed.
- Fixed: zombie arm stumps asked for texture 30+ in a list of 32 entries. Arms now use the 42-entry list of the legs.
- New: above-elbow prostheses (level suffix `Upper`, e.g. `TOC.Prost_NormalArmUpper_L`) for every arm tier and the
  chainsaw arm. Upper-arm socket and elbow hinge on `Bip01_X_UpperArm`, prosthetic forearm on the forearm bone so it
  bends with the animations (`blender_build.build_upper_section`, fit data in `export_fit.upper_arm`).
- Changed: mechanical and medical hands remodelled (hand-shaped palm, thicker fingers, light steel / light polymer)
  and sized like the vanilla hand with fingers (0.13 x 0.079 x 0.054): before they were 30 % shorter and thinner.
- Changed: arm prostheses no longer look bigger than the healthy arm. Shells that replace the limb match its size
  (`ARM_SHELL`), sockets keep 2.5 mm over the skin (`ARM_CL`) with tight subdivision, arm fit rings use a +-7 mm
  band instead of +-14 mm (sockets flared at the elbow and wrist). Measure with `tools/diag_arm_size.py`.
- Fixed: skin showing through arm prostheses. While an arm prosthesis is worn, forearm and upper-arm stumps switch
  to an alternative model cut 5 mm under the socket rim (`setAltModel(toc:ArmProst_X, toc:Arm_X)`), so there is no
  skin inside the socket to poke out in any animation. Hand amputations keep the body forearm (long-sleeve shirts
  are painted on it) and get 1.5 mm more room at the wrist end of the cuff.
- Changed: the hook curves inwards, towards the body (palm side).
- New sandbox options: `SleepingPillAnesthesia` (max share of sleeping pills in the anaesthesia, default 30, was 50)
  and `SelfAmputationHigh` (operate on your own upper arm or thigh, off by default, extra fail and faint risk).
- Fixed: arm prostheses lost most of their socket and shell when the legs were amputated (62 % of the chainsaw arm,
  23-48 % of the others). The game applies the body masks of every clothing item worn above (the leg stumps hide the
  legs) to the textures of the items below, as if they were laid out like the body. Prostheses and tourniquets have
  their own texture atlas, so they now declare `<m_MasksFolder>none</m_MasksFolder>`, like vanilla bags and belts.
- Fixed: a see-through gap at the shoulder seam of arm stumps. The game hides the arm skin texel by texel and the
  stump took a face only if its centre was hidden, so about 20 half-hidden faces were drawn by neither. Stumps now
  take every face with a hidden texel, and the stump textures are transparent where the body still shows (a shirt
  painted on the body stays visible up to the mask edge).
- Fixed: trousers lost the leg from mid-thigh down over a leg stump (and jackets the sleeve and shoulder over an
  arm stump), and a prosthesis under them showed only its foot or hand with nothing above. All TOC locations sat
  after `FULL_TOP`, above almost all clothing, so the stump masks were applied to the clothes. Stumps and
  prostheses now sit above the clothing painted on the body (shirts, long johns, socks, texture skirts and dresses,
  which must stay masked) and below the mesh clothing that covers them: legs after `LONG_DRESS` with vanilla `PANTS`
  moved right after them, arms after `VEST_TEXTURE` (before jerseys, sweaters and jackets). Jerseys now also use
  the "under the sleeve" arm prosthesis model.
- Fixed: the wound on the end of a stump lost 19 % of its disc under any clothing with masks, and 69 % on the left
  leg when both legs were amputated. The wound texture sat in a free UV area partly inside the leg masks; each stump
  cap now maps to a spot inside the hand or foot of its own side, which is only hidden when that limb is covered.
- Changed: amputee trait icons redrawn in the vanilla style (outlined pixel art, shirt or shorts, bandaged stump)
  instead of flat red silhouettes and plain bars (`tools/make_trait_icons.py`).

## 3.0.1

- Fixed: invisible arm or leg when wearing shirts, long johns, skinny jeans or long dresses. Those are body
  textures, not meshes; prostheses are now only trimmed under real clothing meshes (jackets, sweaters,
  trousers, suits).
- Fixed: doctors and nurses did not start with field surgery knowledge (`Knowledge.lua` used a pre-B42 method).
- Fixed: console error when right-clicking a stove or fireplace (cauterize menu).
- Fixed: zombie limb amputations never triggered (Build 42 weapon category check).
- All text translated to the 10 supported languages.

## 3.0.0

First release of the fork: staged field surgery, infection window and diagnosis, sepsis and convalescence,
prosthesis tiers with wear and per-level models, leg amputations with crutches, crawling and above-knee
prostheses, crawler zombies, severed limbs as items, new models and icons, multiplayer hardening.
