---
name: explainer-deck
description: "Make big, clear, self-explanatory slide decks that tell a story to non-technical readers who will read them on their own. Use whenever someone wants to present work, research, a breakthrough, a progress update, a proposal or a launch to leadership, higher-ups, admins, donors or any non-technical audience as slides, a deck or a presentation, especially when they paste rough notes or a timeline and ask to make it clear, visual or presentable."
---

# Explainer deck

Turn someone's rough notes into a deck that a non-technical reader can open alone and fully understand. Nobody will present it, so each slide has to carry its own explanation.

## 1. Follow the author's story

The author's notes already have an order and a reason for it. Treat every story beat they wrote (problem, usual fix, why it fails, advice received, turning point, each result, goals, next step) as its own slide, in their order. Do not compress several beats into one dense slide: a reader loses the thread, and the author feels their story was cut. Thirty simple slides beat ten crowded ones. Merge only beats that say the same thing, or when asked.

A result usually needs its own short run of slides: what it is, how it is usually done, how we do it, how well it works, what is new and what comes next.

Keep names, context and credits the author included. If a line is sensitive (a real person's departure, a dispute), keep their meaning and mention it when you hand over, so they can decide.

## 2. Write each slide so it explains itself

Every content slide has:

1. A plain title that names the topic ("Why we still needed a solution").
2. A one or two sentence explanation: what the reader is looking at and why it matters.
3. One large visual: diagram, comparison table, equation, timeline, bar or labelled points.

Write explanations, not performance. Big one-line statements and dramatic fragments ("15 seconds of silence", "Helpful advice. But...") work only with a speaker; a lone reader finds them vague. When a beat is only text, lay it out as labelled points such as "The problem / What we achieved / Why it matters", each a full sentence.

Explain a technical term the first time it appears, in everyday words.

## 3. Keep claims true

The deck will be forwarded and quoted.

- Check numbers against the source reports, data or code you can reach, not only the notes.
- If a claim goes further than the evidence, show the author the difference and let them choose the wording.
- Say what a number was measured on ("on a test task of..."), and label estimates as projected.
- Never invent a figure, quote or result. Use a visible placeholder and list it in your reply.

## 4. Look

Default to a light theme, keynote style: large serif titles, generous space, soft coloured boxes, one accent colour, the "ours" column of a comparison outlined. No text under 24px. Follow the author's brand, design system or example screenshots when given; examples override these defaults.

`assets/deck.css` is a ready 1920x1080 stylesheet in this style, and `references/layouts.md` has markup for each slide type. Copy and adapt them.

## 5. Build and hand over

- If a slide-deck artifact or slides tool is available, use it and follow its format rules. Otherwise write a single HTML file with one `<section>` per slide, or a .pptx if asked.
- Preview the slides if you can and fix overflow. If you cannot, say so.
- Give the link or file, the slide flow in a few lines, any wording or numbers you changed and why, and that a private link needs sharing before others can open it.

## Revising

Re-read the current deck first: the author may have edited slides by hand. Keep those edits, and change only what the feedback asks, applying a general comment ("explain it properly") to every slide of that kind, not only the one they pointed at.
