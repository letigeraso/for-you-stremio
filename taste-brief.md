# Taste brief (working notes for the add-on build)

Source: 130 ratings in the Taste Calibrator (https://claude.ai/artifact/UaxZV7KDNYjY9CeTiUR9Nv) plus the viewer's own notes, 2026-11-29.
Viewer: UK, in their 60s. Watches on a laptop and TV through Stremio + Torrentio.

## What the ratings say
- **Loves:** dark, witty crime with strong characters: Fargo (film and series), The Big Lebowski, No Country for Old Men, The Godfather, The Sopranos, Breaking Bad, Better Call Saul, Mindhunter, True Detective S1, Succession, Banshees of Inisherin, Parasite, Get Out.
- **Loves:** carefully made true-crime and mystery documentaries: The Jinx, The Staircase, The Imposter, Wild Wild Country, Tiger King, Blackfish.
- **Loves:** smart sci-fi: Arrival, Coherence, Dune Part Two. Likes Primer, Ex Machina, Blade Runner 2049.
- **Loves:** nature documentaries at BBC level: Planet Earth II, A Life on Our Planet.
- **Avoids:** broad modern US sitcoms (The Office US, Brooklyn Nine-Nine, Superbad, Atlanta, Barbie, The White Lotus).
- **Avoids:** action for its own sake (John Wick) and sprawling fantasy or space opera (Game of Thrones, The Expanse, Andor, Stranger Things).
- **Avoids:** slow, melancholy romance and drama (Before Sunrise, Paris Texas, Normal People, Sound of Metal, Pachinko, Station Eleven).
- **Avoids:** sport, food and music documentaries (The Last Dance, Icarus, Jiro, Bourdain, Summer of Soul).
- **Subtitles:** fine for top-tier films (Parasite, Anatomy of a Fall), but skipped a lot of subtitled titles. Don't push them.

## Hard exclusions
Reality TV, soaps, The Hunger Games, Marvel, DC and other superhero franchises.

## Stated loves
- Attenborough and BBC Natural History Unit series (Blue Planet, Africa, Human Planet, Patagonia).
- American Murder-style crafted mystery docs.
- Jack Nicholson (As Good as It Gets, The Shining).
- Hitchcock.
- Sharp older comedy (Murder by Death, Postcards from the Edge, Steel Magnolias).
- UK TV greats.
- "Wicker" and "Heart of the Beast": titles to be confirmed.

## Proposed channels (Stremio catalogs)
1. Natural History Unit: Attenborough and BBC-grade nature.
2. Case Files: crafted true-crime and mystery docs.
3. Hitchcock & the Unexpected: Hitchcock, Hitchcock-alikes, Twilight Zone, Tales of the Unexpected, Inside No. 9.
4. Comedy Greats: sharp older film comedy plus classic UK TV comedy.
5. British Crime & Mystery: UK TV detective and crime greats.
6. Dark & Witty Crime: Fargo, the Coens and their kin (films and series).
7. Nicholson & the New Hollywood: 70s–90s character cinema.
8. Smart Sci-Fi: ideas over explosions.
9. New for You: Films. Recent releases scored against the profile.
10. New for You: Series. New shows and new seasons scored against the profile.

## New-release channels (9 and 10)
- Source: TMDB API (free key). Rebuilt daily by a scheduled GitHub Action, so the add-on stays static files.
- Candidates:
  - TMDB "recommendations" and "similar" for every loved or liked title, kept only if released in the last ~12 months.
  - Themed discover queries: GB production, crime/mystery, dark comedy, whodunit, folk horror, nature documentary, true crime, hard sci-fi keywords.
- Scoring: weights learned from the ratings across genres, keywords, countries, creators and cast (e.g. Coens, Villeneuve, Gilligan, Noah Hawley, BBC NHU, Nicholson), minus avoided traits. Show only titles above a threshold.
- Each title's description starts with the reason ("Because you loved Fargo").
- Films: only titles with a digital release, so Torrentio is likely to have streams. Series: new shows, or a new season aired in the last 6 months.
- Same hard exclusions: TMDB genres Reality 10764 and Soap 10766, Marvel and DC companies, and the superhero keyword.
