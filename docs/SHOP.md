# Shop

Numbers live in `src/shared/Config/Shop.luau`, with the pass and product ids from Creator Hub. Robux prices in the
game come from Roblox; `robux` in the config is only the fallback.

## In Creator Hub (Monetization)

| Pass or product | Id | Robux |
|---|---|---|
| Stash Expansion (pass) | 2135333610 | 399 |
| Secure Pouch +1 (pass) | 2135549115 | 249 |
| Starter Pack | 3756460940 | 79 |
| Small Ruble Pouch | 3756461138 | 49 |
| Ruble Pouch | 3756461247 | 129 |
| Big Ruble Pouch | 3756461387 | 299 |
| Ruble Sack | 3756461541 | 699 |
| Gear Insurance | 3756461932 | 49 |
| Gear Insurance x5 | 3756462223 | 199 |
| Season 1 Pass: Cold Start | 3756462600 | 499 |
| Supply Crate | 3756462799 | 49 |
| Military Crate | 3756463250 | 99 |
| Black Site Crate | 3756463493 | 199 |

Private servers: switch on in Creator Hub. A private server runs lobby and raid together (server/Services/Role).

## Rules the code keeps

- Crates hold looks only, are bought with Robux only, and every chance is shown before buying. They are hidden where
  `PolicyService` says paid random items are restricted.
- Ruble pouches are sold for Robux. Rubles buy gear.
- A receipt is answered with PurchaseGranted only once the save holds it.

## Weapon skins

Add an entry to `src/shared/Config/Skins.luau` (the fields are described there). Nothing else needs to change.
The shop lists them on their own page, WEAPON SKINS, where the eye button opens one in a 3D view (`client/UI/SkinViewer`).
The 60 painted skins (`docs/skins/all.jpg`) come from `assets/source/skins`; its README says how they go live.

## Season

`src/shared/Config/Season.luau`: new `Id`, `Starts` and rewards for the next season. The season pass product's name
and text are in Shop.luau.
