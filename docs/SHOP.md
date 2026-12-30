# Shop

Numbers live in `src/shared/Config/Shop.luau`. Every `id = 0` is waiting for an id from Creator Hub; until then
the game says "Not for sale yet". Robux prices in the game come from Roblox; `robux` in the config is only the fallback.

## Create in Creator Hub (Monetization)

Passes: Stash Expansion 249, Secure Pouch +1 199.

Developer products: Starter Pack 79, Small Ruble Pouch 49, Ruble Pouch 129, Big Ruble Pouch 299, Ruble Sack 649,
Gear Insurance 25, Gear Insurance x5 99, Season 1 Pass: Cold Start 399, Supply Crate 29, Military Crate 59,
Black Site Crate 119.

Private servers: switch on, 100 per month. A private server runs lobby and raid together (server/Services/Role).

## Rules the code keeps

- Crates hold looks only, are bought with Robux only, and every chance is shown before buying. They are hidden where
  `PolicyService` says paid random items are restricted.
- Ruble pouches are sold for Robux. Rubles buy gear.
- A receipt is answered with PurchaseGranted only once the save holds it.

## Weapon skins

Add an entry to `src/shared/Config/Skins.luau` (the fields are described there). Nothing else needs to change.

## Season

`src/shared/Config/Season.luau`: new `Id`, `Starts` and rewards for the next season. The season pass product's name
and text are in Shop.luau.
