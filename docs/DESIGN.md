---
theme: dark
brand: Adommo
source: /home/asif/Documents/brands/adommo/tokens.json
---

# DESIGN.md

## Overview

Design tokens for the [`hotspot/`](../hotspot/) captive portal theme, sourced from the canonical Adommo brand tokens.

## Color Palette

### Dark Mode (Default)

| Token | Value | Usage |
|---|---|---|
| `background` | `#0F1A18` | Page background |
| `surface` | `#1D2927` | Elevated surface |
| `surface-sunken` | `#0A1311` | Sunken container |
| `text` | `#E7EFED` | Primary text and table values |
| `text-secondary` | `#BAC4C2` | Secondary copy |
| `text-muted` | `#8B9795` | Footer and muted captions |
| `border` | `#2E3938` | Table hairlines and input borders |
| `accent` | `#00BEA0` | Primary buttons and links |
| `accent-hover` | `#6DD6BD` | Hover/focus button and link state |
| `focus-ring` | `#009E85` | Input focus outline |
| `text-on-accent` | `#001611` | Button label text |
| `error` | `#F0736A` | Alert and error messages |

### Light Mode (`.lite`)

| Token | Value | Usage |
|---|---|---|
| `background` | `#F3F9F8` | Page background |
| `surface` | `#FFFFFF` | Input background |
| `text` | `#0F1A18` | Primary text |
| `border` | `#D4DDDB` | Hairlines and borders |
| `accent` | `#00786F` | Primary buttons and links |
| `accent-hover` | `#006352` | Hover/focus state |
| `focus-ring` | `#009C83` | Input focus outline |
| `text-on-accent` | `#FFFFFF` | Button label text |
| `error` | `#B3261E` | Alert and error messages |

## Typography & Layout

- **Font family:** `sans-serif, Arial` (zero external web-font dependencies for offline captive-portal compatibility).
- **Container:** `.wrap` max-width `410px` on `>=576px`, full-width on mobile (`<576px`).
- **Controls:** `44px` height, `6px` border radius for inputs and primary action buttons.
