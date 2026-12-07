# Slide layouts

Classes come from `../assets/deck.css`. Fonts: Newsreader (titles), DM Sans (text), JetBrains Mono (labels).
Every content slide starts the same way:

```html
<section id="topic">
<h2>Plain title</h2>
<p class="intro">One or two sentences explaining the slide.</p>
<div class="stage"> <!-- one visual --> </div>
</section>
```

`x-connector` is an arrow element of the Claude Slides format. In plain HTML or pptx, draw an arrow instead.

## Labelled points (for text-only beats)

```html
<div class="points">
<div class="pt"><p class="pt-k">The problem</p><p class="pt-v">A full sentence.</p></div>
<div class="pt"><p class="pt-k">What we achieved</p><p class="pt-v">A full sentence.</p></div>
</div>
```

## Flow diagram (how something works)

```html
<div class="row">
<div class="box cr" style="width:520px; height:300px"><p class="bt">Input</p><p class="bm">short detail</p></div>
<div class="link"><p class="link-l">what happens</p><x-connector class="xc" head="end"></x-connector></div>
<div class="box sf" style="width:520px; height:300px"><p class="bt">Result</p><p class="bm">short detail</p></div>
</div>
```

Wrap boxes in `<div class="machine"><p class="machine-l">...</p>...</div>` to show things that sit together.

## Equation (how a cost adds up)

```html
<div class="row">
<div class="eqb ghost"><p class="eq-n">A</p><p class="eq-l">meaning of A</p></div>
<p class="op">×</p>
<div class="eqb ghost"><p class="eq-n">B</p><p class="eq-l">meaning of B</p></div>
<p class="op">=</p>
<div class="eqb sf"><p class="eq-n">C</p><p class="eq-l">meaning of C</p></div>
</div>
```

## Comparison table (ours outlined)

```html
<div class="tbl" style="width:1600px; height:380px">
<div class="tbl-hl" style="left:1100px; width:500px; height:380px"></div>
<div class="trow thead"><div class="tc" style="width:660px"></div><div class="tc tcc" style="width:440px"><p class="th">Before</p></div><div class="tc tcc" style="width:500px"><p class="th th-hl">Now</p></div></div>
<div class="trow"><div class="tc" style="width:660px"><p class="tl1">Measure</p></div><div class="tc tcc" style="width:440px"><p class="tv">x</p></div><div class="tc tcc" style="width:500px"><p class="tvh">y</p></div></div>
<div class="trow" style="border-bottom:none">...</div>
</div>
```

Height is 140px for the header plus 120px per row.

## Others

- Facts list: `.kv > .krow > p.k-l + p.k-v`
- Four-step history: `.tl4 > .tli > p.tli-k + p.tli-p`
- Time bars (before and after): `.bars > .brow > .btrack > .bseg`, widths proportional to duration
- Numbered goals: `.goals > .goal > p.goal-n + p.goal-t`
- Before/after abilities: two `.box.ghost` holding `.chips > .chip` (`.chip-lost`, `.chip-new`)
- Cover and closing: `section.center` with `h1` and `.cover-sub`

The usable height under the title and explanation is about 650px; split the slide before shrinking text.
