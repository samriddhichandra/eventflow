# Claude AI Prompt Records --- EventFlow

**Project:** EventFlow\
**Tool:** Claude\
**Purpose:** 3D venue visual development and frontend UI/UX refinement\
**Record type:** Original prompts supplied for the work (not a complete
conversation export)

These records preserve the prompts used with Claude. They are kept
separate so the project's AI-assisted design and implementation work is
transparent.

------------------------------------------------------------------------

## 1. Procedural 3D Interactive Venue Amphitheater

**Purpose:** Replace the frontend hero 3D visual with a lightweight
procedural amphitheater and stage dome.

**Original prompt:**

> Replace the hero 3D visual with a lightweight, Apple-grade procedural
> 3D Interactive Venue Amphitheater & Stage Dome built with
> `@react-three/fiber` and `@react-three/drei`.
>
> **Concept --- 3D Architectural Stage & Seating Tiers:** -
> **Centerpiece:** A sleek, minimalist 3D circular concert/event
> amphitheater with a glowing central stage platform, frosted-glass
> acoustic halo ring above it, and 3 concentric curved seating tiers
> with beveled edges. - **Interactive Micro-Motion:** Smooth
> pointer-reactive parallax tilt + subtle wave elevation on individual
> seat segments when hovering, plus gentle continuous rotation and
> scroll-linked camera depth.
>
> **Strict Constraints:** 1. **Theme & Colors:** Extract and reuse ONLY
> my existing CSS variables / Tailwind color tokens from the current
> file for the stage glow, seating tiers, metallic rim, and lighting. Do
> NOT alter my website theme or invent new brand colors. 2.
> **Architecture:** Build ONE isolated, lazy-loaded component
> (`VenueStage3D.tsx`) using zero external `.glb` files (100% procedural
> Three.js geometry so it loads fast and never breaks). 3. **Performance
> & Safety:** Wrap in `<Suspense>`, cap DPR (`dpr={[1, 2]}`), keep all
> existing layout, copy, and logic untouched, and output ONLY
> `VenueStage3D.tsx` plus the minimal diff to mount it.

------------------------------------------------------------------------

## 2. Frontend UI/UX Polish

**Purpose:** Improve the frontend's visual quality while preserving the
existing design system and application behavior.

**Original prompt:**

> Polish the UI/UX of my frontend code to production quality with
> minimal changes and low token/credit usage.
>
> **Strict Rules:** 1. Keep the exact existing theme, layout structure,
> and authentic color palette. Do NOT change colors or theme tokens
> unless a contrast/readability fix is 100% certain to improve it---and
> list any such color tweak clearly. 2. Do NOT break existing
> functionality, props, state, routes, API calls, or business logic. 3.
> Keep edits clean, modular, and aligned with proper frontend component
> architecture (separate presentational UI from logic/data where needed,
> reuse components, avoid over-engineering). 4. Only touch what is
> needed for visual polish, spacing, typography hierarchy, states
> (hover/focus/loading/empty/error), and responsiveness. 5. Keep
> explanations brief and direct. Output only the necessary code changes.
> 6. give updated zip

------------------------------------------------------------------------

## Submission note

This file records the two prompts provided for Claude-assisted EventFlow
frontend work. It is **not** a full Claude chat export, and it does not
claim to reproduce Claude's responses or the complete conversation. If
the assessment requires complete AI conversation exports, add the actual
exported conversations separately when available.
