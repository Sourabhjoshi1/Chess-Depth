---
title: "DepthVision v0.9 Knight: Sharper on Real Screenshots, Reads Coordinates and Whole Book Pages"
seo_title: "DepthVision v0.9 Knight: What's New | ChessDepth"
seo_description: "DepthVision v0.9 Knight reads real chess screenshots more accurately, uses the board's coordinates to turn it the right way, and finds every diagram on a book page."
description: "The second named release of DepthVision, our free chess vision AI. Knight reads real screenshots with arrows and highlights more accurately, uses the board's coordinates to tell which side is at the bottom, and finds every diagram on a book page."
category: News
level: All levels
author: Sourabh Joshi
image: /assets/images/blog/og-depthvision-v09-knight.jpg
image_alt: "DepthVision v0.9 Knight: sharper on real screenshots, reads board coordinates, finds every diagram on a book page"
---

[DepthVision](/ai/) turns a picture of a chess position into a board you can analyse, with the best move and a plain-language explanation of why it works. Each release is named after a chess piece, and today the Pawn becomes a **Knight**.

<div class="cd-highlight" style="border-left:4px solid #6366f1;background:#eef2ff;color:#1f2937;border-radius:.5rem;padding:1rem 1.2rem;margin:1.5rem 0">
<strong>New in v0.9 Knight</strong>
<ul style="margin:.5rem 0 0">
<li><strong>Sharper on real screenshots</strong>, even with arrows, move dots and highlights on the board</li>
<li><strong>Reads the board's coordinates</strong> to tell which side is at the bottom</li>
<li><strong>Finds every diagram on a book page</strong> or worksheet, so you can read them one by one</li>
<li><strong>Smarter chess rules</strong> that catch impossible readings</li>
</ul>
</div>

## Sharper on real screenshots

Screenshots from chess apps are rarely clean. There are arrows from an analysis, dots showing where a piece can move, a highlighted last move, a red glow around a king in check, wooden or marble boards, and phone screenshots shrunk down to send on WhatsApp. These are exactly the things that confused earlier versions.

For Knight we retrained the piece network on **480,000 more squares** drawn the way real apps look, with all of those marks. On our new test of realistic screenshots, Knight reads **70 of 80 boards perfectly**, where v0.8 Pawn read 57.

## The board turned the right way round

When you play Black, your screenshots show the board from Black's side. Earlier versions guessed the side from the pieces, which works well in the middlegame but can fail in an endgame with only a few pieces left.

Most apps print coordinates on the board (a–h along the bottom, 1–8 up the side). Knight now has a small second network that reads those labels in the corner squares. When it is sure, it uses them; when there are no coordinates it still looks at the pieces, now also checking which way the pawns face each other on each file. If it still picks the wrong side, press **Swap sides**. **Flip board** turns your view without changing the position.

## Every diagram on a book page

<figure class="cd-board" style="max-width:420px">
  <picture>
    <source srcset="/assets/images/blog/depthvision-knight-book-page.webp" type="image/webp">
    <img src="/assets/images/blog/depthvision-knight-book-page.png" alt="A book page with four chess diagrams, each found and numbered 1 to 4 by DepthVision v0.9 Knight" width="622" height="702" loading="lazy">
  </picture>
  <figcaption>Knight finds all four diagrams and numbers them.</figcaption>
</figure>

Chess books and worksheets often have four or six diagrams on a page. Before, you had to draw a box around each one. Now Knight finds every diagram, numbers them in reading order, and reads the first. Tap **2**, **3** or **4** under *Your picture* to read the next one. Try it with the new **Book page** example on the [DepthVision page](/ai/).

## Smarter chess rules

After reading the squares, DepthVision checks that the position makes sense: one king each, no pawns on the first or last rank, at most eight pawns a side. Knight adds one more rule. A side can only have more than two knights, bishops or rooks, or more than one queen, if a pawn has promoted, so the extra pieces can't outnumber the missing pawns. If they do, the least certain one is corrected.

## The numbers

We only release a new version when it beats the last one and every real test photo still reads perfectly. Across our 480 test boards:

| Test | v0.8 Pawn | v0.9 Knight |
| --- | --- | --- |
| Realistic screenshots (arrows, highlights, coordinates) | 57 / 80 | **70 / 80** |
| The same, with piece styles never seen in training | 39 / 60 | **44 / 60** |
| Book diagrams | 49 / 60 | **54 / 60** |
| Book diagrams, unseen piece styles | 46 / 60 | 46 / 60 |
| Flat screen boards | 56 / 60 | **60 / 60** |
| Screen boards, unseen piece styles | 46 / 60 | **51 / 60** |
| Mixed board and piece styles | 58 / 100 | **64 / 100** |
| **All boards read perfectly** | 351 / 480 | **389 / 480** |

On pages with several diagrams, Knight found 77 of 82 diagrams in our test.

## What's next: v1.0 Bishop

The next release, **Bishop**, is about photos of real 3D boards: take a picture of the board in front of you and get the position and the best move. You can follow every release on the [versions page](/ai/versions/).

## Help make it better

If DepthVision misreads a board, fix the pieces and press **Send the corrected position**. We receive only 64 small grey squares and the corrected position, never your picture or any account details, and every example helps train the next version.

[Try DepthVision v0.9 Knight](/ai/)
