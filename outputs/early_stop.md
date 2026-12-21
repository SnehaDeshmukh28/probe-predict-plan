# Agree-and-stop parallel sampling (offline evaluation)


## MATH (100 problems)

| method | accuracy | laptop s | stopped early |
|---|---|---|---|
| 1.7B 2K stop@2-of-3 | 0.395 | 17 | 0% |
| 1.7B 2K stop@2-of-4 | 0.404 | 20 | 0% |
| 1.7B 2K stop@2-of-8 | 0.403 | 33 | 1% |
| 1.7B 4K stop@2-of-3 | 0.561 | 37 | 15% |
| 1.7B 4K stop@2-of-4 | 0.573 | 45 | 18% |
| 1.7B 4K stop@2-of-8 | 0.591 | 75 | 24% |
| 1.7B 8K stop@2-of-3 | 0.645 | 79 | 43% |
| 1.7B 8K stop@2-of-4 | 0.652 | 96 | 49% |
| 1.7B 8K stop@2-of-8 | 0.665 | 161 | 58% |
| 4B 2K stop@2-of-3 | 0.598 | 33 | 1% |
| 4B 2K stop@2-of-4 | 0.607 | 39 | 1% |
| 4B 2K stop@2-of-8 | 0.613 | 59 | 2% |
| 4B 4K stop@2-of-3 | 0.720 | 71 | 24% |
| 4B 4K stop@2-of-4 | 0.723 | 83 | 26% |
| 4B 4K stop@2-of-8 | 0.720 | 129 | 30% |
| 4B 8K stop@2-of-3 | 0.844 | 131 | 62% |
| 4B 8K stop@2-of-4 | 0.846 | 153 | 66% |
| 4B 8K stop@2-of-8 | 0.843 | 238 | 72% |
| 8B 2K stop@2-of-3 | 0.596 | 58 | 1% |
| 8B 2K stop@2-of-4 | 0.598 | 66 | 1% |
| 8B 2K stop@2-of-8 | 0.605 | 99 | 2% |
| 8B 4K stop@2-of-3 | 0.748 | 115 | 26% |
| 8B 4K stop@2-of-4 | 0.753 | 132 | 28% |
| 8B 4K stop@2-of-8 | 0.755 | 201 | 33% |
| 8B 8K stop@2-of-3 | 0.850 | 197 | 67% |
| 8B 8K stop@2-of-4 | 0.856 | 225 | 71% |
| 8B 8K stop@2-of-8 | 0.863 | 338 | 75% |

**Best-accuracy-per-time frontier without agree-and-stop:** 1.7B 2K x1 (0.38, 10s) -> 1.7B 2K x4 (0.40, 20s) -> 1.7B 4K x1 (0.54, 21s) -> 4B 2K x1 (0.57, 23s) -> 4B 2K x4 (0.61, 39s) -> 1.7B 8K x1 (0.61, 42s) -> 4B 4K x1 (0.71, 46s) -> 8B 4K x1 (0.74, 79s) -> 4B 8K x1 (0.83, 80s) -> 8B 8K x1 (0.83, 130s) -> 4B 8K x4 (0.85, 165s) -> 8B 8K x4 (0.86, 245s) -> 8B 8K x8 (0.86, 389s)

**Frontier with agree-and-stop allowed:** 1.7B 2K x1 (0.38, 10s) -> 1.7B 2K stop@2-of-3 (0.40, 17s) -> 1.7B 2K stop@2-of-4 (0.40, 20s) -> 1.7B 4K x1 (0.54, 21s) -> 4B 2K x1 (0.57, 23s) -> 4B 2K stop@2-of-3 (0.60, 33s) -> 4B 2K stop@2-of-4 (0.61, 39s) -> 1.7B 8K x1 (0.61, 42s) -> 4B 4K x1 (0.71, 46s) -> 4B 4K stop@2-of-3 (0.72, 71s) -> 8B 4K x1 (0.74, 79s) -> 4B 8K x1 (0.83, 80s) -> 8B 8K x1 (0.83, 130s) -> 4B 8K stop@2-of-3 (0.84, 131s) -> 8B 8K stop@2-of-3 (0.85, 197s) -> 8B 8K stop@2-of-4 (0.86, 225s) -> 8B 8K stop@2-of-8 (0.86, 338s)

| time budget | best without | best with agree-and-stop | gain |
|---|---|---|---|
| 10s | nan | nan | +nan pts |
| 17s | 0.376 | 0.395 | +1.9 pts |
| 20s | 0.403 | 0.404 | +0.0 pts |
| 21s | 0.403 | 0.404 | +0.0 pts |
| 23s | 0.537 | 0.537 | +0.0 pts |
| 33s | 0.571 | 0.571 | +0.0 pts |
| 39s | 0.607 | 0.607 | +0.0 pts |
| 42s | 0.607 | 0.607 | +0.0 pts |
| 46s | 0.610 | 0.610 | +0.0 pts |
| 71s | 0.709 | 0.709 | +0.0 pts |
| 79s | 0.709 | 0.720 | +1.1 pts |
| 80s | 0.826 | 0.826 | +0.0 pts |
| 130s | 0.834 | 0.834 | +0.0 pts |
| 131s | 0.834 | 0.844 | +1.1 pts |
| 197s | 0.846 | 0.846 | +0.0 pts |
| 225s | 0.846 | 0.856 | +1.0 pts |
| 338s | 0.856 | 0.863 | +0.7 pts |

## AIME (60 problems)

| method | accuracy | laptop s | stopped early |
|---|---|---|---|
| 1.7B 4K stop@2-of-3 | 0.107 | 38 | 0% |
| 1.7B 4K stop@2-of-4 | 0.121 | 46 | 0% |
| 1.7B 8K stop@2-of-3 | 0.185 | 96 | 7% |
| 1.7B 8K stop@2-of-4 | 0.188 | 119 | 10% |
| 1.7B 16K stop@2-of-3 | 0.274 | 248 | 22% |
| 1.7B 16K stop@2-of-4 | 0.287 | 309 | 25% |
| 4B 4K stop@2-of-3 | 0.276 | 70 | 1% |
| 4B 4K stop@2-of-4 | 0.271 | 82 | 2% |
| 4B 8K stop@2-of-3 | 0.453 | 162 | 19% |
| 4B 8K stop@2-of-4 | 0.467 | 194 | 20% |
| 4B 16K stop@2-of-3 | 0.653 | 337 | 55% |
| 4B 16K stop@2-of-4 | 0.658 | 405 | 58% |
| 8B 4K stop@2-of-3 | 0.287 | 114 | 2% |
| 8B 4K stop@2-of-4 | 0.304 | 132 | 2% |
| 8B 8K stop@2-of-3 | 0.454 | 246 | 21% |
| 8B 8K stop@2-of-4 | 0.471 | 288 | 23% |
| 8B 16K stop@2-of-3 | 0.665 | 469 | 57% |
| 8B 16K stop@2-of-4 | 0.679 | 544 | 60% |

**Best-accuracy-per-time frontier without agree-and-stop:** 1.7B 4K x1 (0.10, 21s) -> 4B 4K x1 (0.28, 45s) -> 4B 8K x1 (0.42, 95s) -> 8B 8K x1 (0.43, 157s) -> 4B 16K x1 (0.60, 181s) -> 8B 16K x1 (0.63, 282s) -> 4B 16K x4 (0.66, 437s) -> 8B 16K x4 (0.68, 605s)

**Frontier with agree-and-stop allowed:** 1.7B 4K x1 (0.10, 21s) -> 1.7B 4K stop@2-of-3 (0.11, 38s) -> 4B 4K x1 (0.28, 45s) -> 4B 8K x1 (0.42, 95s) -> 8B 8K x1 (0.43, 157s) -> 4B 8K stop@2-of-3 (0.45, 162s) -> 4B 16K x1 (0.60, 181s) -> 8B 16K x1 (0.63, 282s) -> 4B 16K stop@2-of-3 (0.65, 337s) -> 4B 16K stop@2-of-4 (0.66, 405s) -> 8B 16K stop@2-of-3 (0.67, 469s) -> 8B 16K stop@2-of-4 (0.68, 544s)

| time budget | best without | best with agree-and-stop | gain |
|---|---|---|---|
| 21s | nan | nan | +nan pts |
| 38s | 0.096 | 0.107 | +1.1 pts |
| 45s | 0.275 | 0.275 | +0.0 pts |
| 95s | 0.275 | 0.276 | +0.1 pts |
| 157s | 0.433 | 0.433 | +0.0 pts |
| 162s | 0.433 | 0.433 | +0.0 pts |
| 181s | 0.433 | 0.453 | +1.9 pts |
| 282s | 0.604 | 0.604 | +0.0 pts |
| 337s | 0.629 | 0.653 | +2.4 pts |
| 405s | 0.629 | 0.653 | +2.4 pts |
| 469s | 0.658 | 0.665 | +0.7 pts |
| 544s | 0.658 | 0.665 | +0.7 pts |
