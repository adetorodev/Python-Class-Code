# saleManagement — Project Overview

Stock & Sales management system in two versions.

## Projects in this folder

| Version      | Folder        | Type          | How to use                        |
| ------------ | ------------- | ------------- | --------------------------------- |
| Terminal     | `saleterminal/` | Tkinter GUI  | → [`saleterminal/howTouse.md`](saleterminal/howTouse.md) |
| GUI + SQLite | `saleGUI/`    | Tkinter + SQLite | → [`saleGUI/howTouse.md`](saleGUI/howTouse.md) |

## Shared notes

- Both are Tkinter apps (no third-party packages needed)
- Core OOP classes: `Product`, `Inventory`, `Sale`
- The `saleGUI` version persists everything to SQLite (`shop.db`), so data
  survives restarts