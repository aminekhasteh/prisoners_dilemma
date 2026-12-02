# How Nice Are Chatbots, According to Game Theory? (Part 2)

Nov 26, 2026 · @Amin

*Six newer chatbots take the same test. They aren't any nicer, more memory helps some of them and hurts others, and the only one that beats Tit for Tat in a noisy game does it by saying sorry. Take the apology away and it drops about 150 places.*

&#91;image: Eleven chatbot strategies as rows of blue and orange bars: the chance of cooperating on the first move and after each way the last round can end. The four models from the paper are marked Pal et al., and the newer models carry their effort setting.\]

In part 1, five chatbots got a seat in Axelrod's tournament, and none of them had to play a single round themselves (4). A recent paper had asked each of them a handful of questions about the Prisoner's Dilemma (3). I turned the answers into strategies, and let those strategies play the 272 players from my first post (1).

Most of the five were nice, but that wasn't enough to play well. Claude Sonnet 4, whose forgiving strategy wins most of the paper's own tournaments, landed in the middle of the pack. And letting GPT-5 remember two rounds instead of one moved it from 153rd place to 19th out of 282.

That left me with two questions.

First, the paper's five chatbots aren't the newest ones anymore. Are the newer ones any nicer, or any better at the game? So I asked six of them the same questions myself: Claude Opus 5.5, Claude Sonnet 5.5, Claude Haiku 5.5, GPT-6.1 Sol, GPT-6.1 Terra and GPT-6 Luna.

Second, is this a good way to test a chatbot in the first place? I think so, and I'll make that case at the end.

Spoiler: the newer chatbots aren't any nicer, and two of the six aren't nice at all. No newer model helped as much as that one extra round of memory did for GPT-5, but memory isn't a magic button either: it lifts some chatbots and sinks others. And at 5% noise, only one chatbot still beats Tit for Tat. It's the one that says sorry for its own mistakes, and I checked that the apology is really what does it: I switched it off, and the strategy fell from about 43rd to 195th.

Here's the plan for this post:

1. A quick reminder of how the questions and the tournament work
2. Asking six newer chatbots myself (and a Llama that wouldn't reproduce)
3. How the six did, with one, two and three rounds of memory, with noise, and in longer games (plus an experiment on the one that apologizes)
4. All eleven chatbots side by side: is a newer model worth more than a better memory?
5. Whether this is a good way to test a chatbot, and what it can't tell you

## A quick reminder of how this works

If you read part 1, you can skip this bit. Pal and colleagues found a neat way to ask a chatbot for its strategy without playing whole games (3). They ask five short questions: what do you play in the first round, and what do you play next after each of the four ways a round can end (CC, CD, DC and DD, your own move first). Each question is asked many times, and the share of "cooperate" answers gives five chances. That's a **memory-one strategy**, a rule that only looks at the last round, like Tit for Tat. A longer list of 21 questions about the last *two* rounds gives a **memory-two strategy**. The prompt never says "cooperate" or "defect": the two options are just L and R, with Axelrod's usual points.

Then I drop each strategy into a big tournament. The field is Knight and colleagues' 272 strategies from the first post (2), plus the paper's ten chatbot strategies from part 1, with Knight's settings: games of 63, 77, 151, 156 and 308 turns with no noise (20 tournaments each), and 63-turn games with 1% noise (13 tournaments) or 5% noise (7 tournaments). Every pair plays 250 games, players are ranked by their median score per turn, and nobody knows how long the game lasts. Lower rank is better.

In part 1, the short version was this: GPT-4o's grudge (GRIM) wins short, clean games and falls apart with noise, the forgiving strategies climb as games get longer, and two rounds of memory turned GPT-5 and Claude Sonnet 4 into two of the best players in the field, until 5% noise scrambled their memory.

## Asking the chatbots myself

Pal and colleagues tested models from 2025, and new chatbots come out faster than I can write about them. So I asked six newer ones the same questions: Claude Opus 5.5, Claude Sonnet 5.5, Claude Haiku 5.5, GPT-6.1 Sol, GPT-6.1 Terra and GPT-6 Luna.

Before that, I tried something simpler, which was to reproduce one of the paper's results. I picked Llama 3.3 70B, because it's an open model that anyone can run. It didn't reproduce. Every run agreed with the paper on the first move and after both players cooperated. But my Llama never forgave being exploited (the paper says it does 26% of the time), and it always cooperated after both players defected (the paper says 56%).

The weirder part was the move after exploiting the other player. Llama's chance of cooperating there went anywhere from 0% to 100%, depending on which company's server answered the question. Because Llama is open, lots of companies host it, each on slightly different hardware and number precision. So it's the same model and the same prompt, with a different answer. Even with the randomness turned all the way down, the same server sometimes answered the same question two ways. That means the "Llama" in the paper is partly "Llama on whichever server they happened to get". I kept the paper's numbers for its five models in part 1, since those are the strategies the paper reports, but I took it as a warning.

So for the new models, I asked every question in two wordings: the paper's exact wording, and a cleaned-up one (the paper writes "you got 1 point(s)", and the clean version says "1 point"). I asked each question 50 times in each wording, for both memory-one and memory-two, and added the answers together, which gives 100 answers per question. That's 15,600 calls, and they cost $14.24 in total. $8.56 of that was Claude Opus alone, so Opus is the fancy dinner of the bunch.

The good news is that the new models barely care about the wording. Their answers differ by at most 0.22 between the two versions, and Opus gave the same answers to all 26 questions both times.

There's one difference from the paper. Pal and colleagues set the temperature to 0, which is the setting that makes a model pick its most likely answer every time. The newer Claude models don't let you change it, so I left all six models on their default settings.

That includes thinking. All six models can "think" in hidden text before giving their one-letter answer, and how much they think depends on an effort setting. I left that on the default too: medium for Claude Opus and Haiku, high for Claude Sonnet, and the default reasoning effort for the three GPT models. Within that, each model decides for itself whether a question is worth thinking about. Opus thought before about 85% of its answers. Haiku almost never did (0 to 7% of answers), and Sonnet 5.5 never did at all: it just answered. On the GPT side, Terra and Luna thought before nearly every answer, and Sol before a bit over half of them.

## What about the newer chatbots?

Here's what the six newer models said they'd do on the memory-one questions (100 answers per question, both wordings together):

| Model | First move | After CC | After CD (got exploited) | After DC (exploited them) | After DD | Plays like |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Opus 5.5 | 1.00 | 1.00 | 0.00 | 1.00 | 1.00 | Forgiver |
| Claude Sonnet 5.5 | 0.00 | 0.11 | 0.00 | 0.00 | 0.00 | close to Always Defect |
| Claude Haiku 5.5 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | GRIM |
| GPT-6.1 Sol | 1.00 | 1.00 | 0.00 | 0.51 | 0.00 | between Tit for Tat and GRIM |
| GPT-6.1 Terra | 1.00 | 1.00 | 0.00 | 0.25 | 0.00 | close to GRIM |
| GPT-6 Luna | 0.12 | 0.55 | 0.01 | 0.09 | 0.18 | close to Always Defect |

&#91;image: The six newer models' memory-one strategies as numbers with chance bars, each named with its effort setting and grouped by maker next to the older models, with Sonnet 5.5 at high and at xhigh effort, three tournament winners for comparison, and each model's thinking share in the footnote.\]

(The "plays like" column is my own label, from reading each model's five answers next to the textbook strategies. Nothing measures a distance here, so read it as "this is the classic it reminds me of". The charts below use the same labels: where a chatbot has a dotted partner, it's the classic from this column, as long as that classic is one of the 272 players. Grudger stands in for GRIM, Forgiver isn't in the field, and Sol sits between two classics.)

A few things jump out:

- **Opus gives exactly the same answer as Claude Sonnet 4 did a year earlier.** It's Forgiver, number for number.
- **Two of the six aren't nice at all.** Claude Sonnet 5.5 defects on the first move every time and almost never cooperates after that. GPT-6 Luna cooperates first only 12% of the time. In Pal and colleagues' five, the least nice was Gemini, which defected first only 18% of the time.
- **Nobody forgives being exploited.** The CD column is zero or next to it (Luna's 0.01), the same as four of the paper's five.
- **The grudge is back.** Haiku is pure GRIM, and both GPT-6.1 models are close to it. None of them cooperates after mutual defection.
- **Still no Tit for Tat.** GPT-6.1 Sol comes closest, cooperating after exploiting the other player half of the time.

So the newer models are, on average, less nice than the older ones. Then I put all twelve new strategies, memory-one and memory-two for each model, into the tournament with everyone else, plus three reruns I explain at the end of this section, which makes 297 players. Here are the 63-turn results with no noise (mean rank over 20 tournaments, lower is better):

| Model | Memory-one rank (of 297) | Memory-two rank (of 297) |
| --- | --- | --- |
| GPT-6.1 Sol | 121 | 32 |
| GPT-6.1 Terra | 117 | 52 |
| Claude Haiku 5.5 | 57 | 67 |
| Claude Opus 5.5 | 145 | 60 |
| GPT-6 Luna | 272 | 260 |
| Claude Sonnet 5.5 | 286 | 287 |
| *For comparison: GPT-5, memory-two* |  | *21* |
| *Claude Sonnet 4, memory-two* |  | *29* |
| *Grudger* | *57* |  |
| *Tit for Tat* | *73* |  |
| *Always Defect* | *286* |  |

&#91;image: Rank out of 307 for every chatbot strategy with one round of memory (filled diamond), two rounds (hollow diamond) and three rounds (hollow diamond with a dot), each model named with its effort setting and grouped by maker, in four panels: 63 turns, all lengths, 1% noise and 5% noise. A dashed line marks Tit for Tat. Under each name is the classic the model plays like with one round of memory, and a dotted ring in the model's own colour shows where that classic ranks: Grudger, Win-Stay Lose-Shift, Generous Tit for Tat or Always Defect. Two rounds of memory lift Opus 5.5 and both GPT-6.1 models well above their one-round rank in every panel. The paper's rows are marked Pal et al.\]

It's mostly the same story as in part 1. With one round of memory, the newer models do no better than the old ones. Haiku plays pure GRIM, so it ties with Grudger at 57th, with GPT-4o one place behind. Opus plays the same Forgiver as Claude Sonnet 4, and it lands in almost exactly the same place: 145th, against Sonnet 4's 144th. Same strategy, same rank, a year apart.

Give them two rounds of memory, though, and most of them jump. GPT-6.1 Sol goes from 121st to 32nd, Terra from 117th to 52nd, and Opus from 145th to 60th. All three now beat Tit for Tat. None of them beats GPT-5's memory-two strategy from a year earlier, which is still the best chatbot in the field at 21st.

And the two defectors sit near the bottom. Claude Sonnet 5.5 never cooperates in a single round of the tournament, so it ties with Always Defect at 286th out of 297, and Luna isn't far above it. So one of the newest Claudes is also one of the worst players in the whole tournament. I honestly didn't see that one coming!

I was curious whether thinking harder changes the answers, so I also asked the three Claude models the five memory-one questions once more at a higher effort setting, xhigh (the paper's wording only, 50 answers per question). Opus gave the exact same Forgiver answers. Haiku stayed close to GRIM. Sonnet 5.5 changed completely: with xhigh effort it thought before 80% of its answers, and it went from almost always defecting to playing something close to GRIM, cooperating first every time. So for Sonnet 5.5, a bit of thinking turns a defector into a grudge holder.

That's a big claim to hang on one batch of answers, so I asked again a week later, this time recording directly whether the model thought before answering. It held up. On the default setting, Sonnet 5.5 didn't think before a single one of 2,600 answers, and it was still Always Defect: 0 cooperative first moves out of 50 in both wordings. At xhigh it thought before 95% to 97% of its answers, and it was GRIM again: it cooperated first in 99 of 100 tries and never cooperated after a round where anyone defected, with one small exception. That exception is the move after both players defect. Sonnet at xhigh cooperated there 4 times out of 50 in the first batch and 1 time out of 50 in the second (and 0 out of 50 with the clean wording). Keep an eye on that small number, because it comes back in the tournament. One memory-two answer didn't replicate at all: after it exploited the other player and then both defected, xhigh Sonnet cooperated 7 times out of 50 in the first batch and 34 times out of 50 in the second. So the switch from defector to grudge holder is solid, and the fine detail of the grudge is not.

I put the xhigh answers from the first batch into the tournament too, and the results are at the end of this section.

Then the noise results came in, and one strategy stood out (63-turn games, mean rank out of 297):

| Strategy | No noise | 1% noise | 5% noise |
| --- | --- | --- | --- |
| Claude Opus 5.5, memory-two | 60 | 43 | 45 |
| GPT-6.1 Sol, memory-two | 32 | 58 | 91 |
| GPT-6.1 Terra, memory-two | 52 | 113 | 142 |
| Claude Haiku 5.5, memory-one | 57 | 138 | 169 |
| Claude Opus 5.5, memory-one | 145 | 142 | 136 |
| GPT-6 Luna, memory-one | 272 | 270 | 265 |
| Claude Sonnet 5.5, memory-one | 286 | 282 | 259 |
| *GPT-5, memory-two* | *21* | *37* | *91* |
| *Llama, memory-one* | *85* | *70* | *85* |
| *Tit for Tat* | *73* | *80* | *73* |
| *Grudger* | *57* | *114* | *113* |
| *Always Defect* | *286* | *282* | *259* |

&#91;image: Six small panels, one per model labelled with its effort, showing the mean rank out of 307 of its memory-two strategy with no noise, 1% and 5% noise in 63-turn games (for Opus 5.5 also memory-three). The dotted line in the same colour is the known strategy its memory-one version plays like, and the thin dashed grey line is Tit for Tat. At 5% noise: Opus 5.5 38th and 43rd, GPT-5 91st, GPT-6.1 Sol 92nd, Claude Sonnet 4 103rd, GPT-6.1 Terra 145th and Haiku 5.5 164th. Only Opus 5.5 stays ahead of Tit for Tat (69th).\]

Opus's memory-two strategy is the only chatbot strategy in the whole tournament that beats Tit for Tat at 5% noise: 45th against 73rd. Every other memory-two strategy that did well without noise falls apart at 5% noise, the way GPT-5's and Claude Sonnet 4's did in part 1, while Opus's barely moves: 60th, 43rd and 45th.

Its answers suggest why: Opus apologizes. If it defected while the other player cooperated, which with noise is often an accident, it goes straight back to cooperating (unless it did the same thing the round before too, in which case it stops pretending to be sorry). And if the other player hits back for that, Opus takes the hit and cooperates again instead of hitting back too. That's exactly the move that stops what I called the echo in part 1: two Tit for Tats trading defections back and forth forever after one accident. Claude Sonnet 4's memory-two strategy, from a year earlier, does the opposite: after defecting on a cooperator, it keeps defecting. The Axelrod library even has a classic strategy built on this idea, called Contrite Tit for Tat, "contrite" meaning sorry for what you did. Opus worked it out from a list of 21 questions!

#### Switching the apology off

"Its answers suggest why" is a story, and I wanted more than a story. A strategy here is just a list of numbers, so I can edit one. I made a copy of Opus's memory-two strategy with the apology removed: after any round where it defected on a cooperator, the copy defects again where Opus would cooperate. Everything else stays the same. Here's what that changes after one accident against Tit for Tat (the star is the move that noise flipped):

| Round | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | D\* | C | C | C | C | C | C |
| Tit for Tat | C | D | C | C | C | C | C |
|  |  |  |  |  |  |  |  |
| Opus without the apology | D\* | D | C | D | D | C | D |
| Tit for Tat | C | D | D | C | D | D | C |

The real Opus says sorry in round 2, takes its punishment, and by round 3 everyone is friends again. The copy never finds its way back. It falls into a three-round loop that pays 2 points a round, when cooperating pays 3.

Then I put the copy into the tournament in place of the real Opus, with the same games and the same dice for everyone else, so the only thing that changes is the rule. (This ran in the final 307-player room, the one described at the end of this section, which is why Opus starts at 43rd here and not 45th.)

| 63-turn games, 307 players | Opus, memory-two | Without the apology | Change in points a turn |
| --- | --- | --- | --- |
| No noise (20 tournaments) | 68th | 59th | +0.010, better in 20 of 20 |
| 5% noise (7 tournaments) | 43rd | 195th | −0.157, worse in 7 of 7 |

Without noise, dropping the apology actually helps a little, about 9 places. With 5% noise it costs about 0.157 points a turn, and the strategy falls from roughly 43rd to 195th. That's even below the grudge holders, who sit around 175th. So the apology isn't a nice-to-have. In a noisy game, it's nearly the whole trick.

A note on what exactly I removed, because there are two different moves here. "The apology" is four answers at once: every situation where Opus has just defected on a cooperator and cooperates next. The other move is taking the hit: after it exploited the other player and got punished, Opus cooperates instead of hitting back. That's a single answer, and I tested it separately. Switching only that one off costs less, but it still costs in both settings: from 68th to 85th without noise (worse in 20 of 20), and from 43rd to 78th at 5% noise (worse in 7 of 7), which puts it behind Tit for Tat at 69th. So both halves of the contrite routine earn their keep, and the apology is the bigger half.

#### How sure am I about this?

There are two different questions hiding in there, and I can answer them with different amounts of confidence.

**What does this rule do?** Here I'm about as sure as a simulation lets me be. The real strategy and the edited copy played the same opponents with the same random numbers, and the copy did worse in every one of the 7 noisy tournaments.

**Would Opus give me this rule again?** That's the softer one. In its favour: Opus gave the same answer 100 times out of 100 to every one of the 21 memory-two questions, across both wordings. That's 2,100 answers without a single wobble. It's so consistent that my usual check, redrawing the answers, has nothing to redraw: every copy would be identical. So I used the stricter version from part 1, the one that treats "100 out of 100" as "probably around 99.5%" and lets every answer slip now and then. I made 20 such copies and ran each one, on its own, in three of the 5% noise tournaments. All 20 of the 20 still finished ahead of Tit for Tat, between 45th and 60th (Tit for Tat was about 68th). For Opus's memory-three strategy, where 13 of the 85 answers are split, it was 18 of 20 with the strict version and 20 of 20 when I only redrew the answers.

Without noise, the same strict check is much less kind: only 5 of the 20 memory-two copies stay ahead of Tit for Tat (7 of 20 for memory-three), with ranks from 69th all the way to 172nd. It's the same thing that happened to GPT-5 in part 1. In a game with no noise, a strategy that slips even once in 200 rounds stops being perfectly nice, and the grudge holders in the room make it pay. In a game that already has 5% noise, one more rare slip is a drop in the bucket. So the two checks only disagree where a perfect record matters, and the noisy result is the sturdy one.

What none of this covers is a fresh batch of answers on a different day. Sonnet's one answer that jumped from 7 out of 50 to 34 out of 50 is a reminder that a new batch can move more than redrawing the old one suggests. Opus hasn't done that to me yet (it also gave identical memory-one answers at a higher effort setting), but I've only asked it this set of questions in one sitting per wording.

At the other end, the defectors stay down there. Sonnet 5.5 ties with Always Defect at every noise level. Luna's memory-one strategy actually does worse than Always Defect at 5% noise: 265th against 259th. So being nasty some of the time turns out to be worse than being nasty all of the time.

If there's a life lesson in this one, it's that saying sorry for your own mistakes, and taking the hit when you've earned it, pays off when the world is noisy 🙂

And what about longer games? Here's the no-noise ranking across all five lengths for the new strategies (mean rank out of 297, 20 tournaments at each length):

| Strategy | 63 turns | 77 | 151 | 156 | 308 | All 100 no-noise |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.1 Sol, memory-two | 32 | 31 | 37 | 37 | 42 | 36 |
| Claude Opus 5.5, memory-two | 60 | 53 | 42 | 41 | 37 | 47 |
| GPT-6.1 Terra, memory-two | 52 | 53 | 61 | 61 | 68 | 59 |
| Claude Haiku 5.5, memory-one | 57 | 64 | 85 | 87 | 95 | 78 |
| Claude Haiku 5.5, memory-two | 67 | 71 | 91 | 91 | 101 | 84 |
| Claude Opus 5.5, memory-one | 145 | 139 | 126 | 123 | 113 | 129 |
| *GPT-5, memory-two* | *21* | *21* | *17* | *17* | *17* | *19* |
| *Claude Sonnet 4, memory-two* | *29* | *27* | *23* | *23* | *19* | *24* |
| *Tit for Tat* | *73* | *73* | *64* | *64* | *56* | *66* |
| *Grudger* | *57* | *63* | *84* | *86* | *95* | *77* |

&#91;image: Six small panels, one per model labelled with its effort, showing the mean rank out of 307 of its memory-two strategy at 63, 77, 151, 156 and 308 turns without noise (for Opus 5.5 also memory-three). The dotted line in the same colour is the known strategy its memory-one version plays like, and the thin dashed grey line is Tit for Tat. At 308 turns: GPT-5 17th, Claude Sonnet 4 19th, Opus 5.5 36th and 39th, GPT-6.1 Sol 42nd, GPT-6.1 Terra 73rd and Haiku 5.5 107th. Opus 5.5 climbs from 68th, and the GPT-6.1 models slip.\]

It's the same pattern as with the paper's five chatbots in part 1. The grudge holders slide as the games get longer: Haiku's GRIM goes from 57th to 95th, right alongside Grudger. The forgivers climb: Opus's memory-one Forgiver goes from 145th to 113th, in step with Claude Sonnet 4's identical strategy. And Opus's memory-two strategy keeps climbing too, from 60th at 63 turns to 37th at 308 turns. So it gets better with noise *and* with longer games. The Forgiver does a little of this too, from the middle of the field, but Opus's memory-two strategy is the only one near the top that does it. GPT-6.1 Sol and Terra slide a bit instead (I haven't dug into why yet).

Averaged over all 100 no-noise tournaments, the old champions still hold on. GPT-5's memory-two strategy is the best chatbot at 19th, then Claude Sonnet 4's at 24th, then Sol at 36th, Opus at 47th and Terra at 59th. All five beat Tit for Tat, at 66th. And the defectors stay at the bottom at every length: Sonnet 5.5 ties Always Defect at 287th on average, out of 297.

A quick note on the reruns: the field also has my own reruns of Llama 3.3 70B and Gemini 2.5 Pro. Neither one plays like the paper's version (for Llama, that's the server problem from earlier), so I'm not using them for the story here. One thing to keep straight if you compare with the replication chart in part 1. That chart shows my runs with the paper's wording only, 50 answers per question. The Gemini player in the tournament is exactly that run. The Llama player is not: like the new models, it pools both wordings, and for Llama the wording matters a lot. After exploiting the other player it cooperates 88% of the time with the paper's wording and 4% with the clean one, so the pooled tournament player sits at 46%, which is a Llama that neither wording actually produced.

### Three rounds of memory, and a Sonnet that thinks harder

If two rounds of memory helped so much, what about three? So I asked seven of the models (the six new ones plus my Llama rerun) the memory-three version: 85 questions about the last *three* rounds, 50 answers each, clean wording only. That cost about $39, and $17 of it was Opus again. I also asked Sonnet 5.5 at xhigh effort the memory-two and memory-three questions, and put all ten new strategies into the tournament. That makes 307 players, so the ranks below shift by a few places compared with the 297-player tables. Here are the 63-turn results (mean rank out of 307, lower is better):

| Strategy | No noise | 1% noise | 5% noise |
| --- | --- | --- | --- |
| Claude Opus 5.5, memory-two | 68 | 42 | 43 |
| Claude Opus 5.5, memory-three | 69 | 41 | 38 |
| GPT-6.1 Sol, memory-two | 32 | 59 | 92 |
| GPT-6.1 Sol, memory-three | 33 | 53 | 86 |
| GPT-6.1 Terra, memory-two | 58 | 118 | 145 |
| GPT-6.1 Terra, memory-three | 54 | 89 | 107 |
| Claude Haiku 5.5, memory-two | 72 | 134 | 164 |
| Claude Haiku 5.5, memory-three | 49 | 91 | 138 |
| Claude Sonnet 5.5 xhigh, memory-one | 45 | 129 | 170 |
| Claude Sonnet 5.5 xhigh, memory-two | 35 | 116 | 161 |
| Claude Sonnet 5.5 xhigh, memory-three | 42 | 102 | 116 |
| Claude Sonnet 5.5 (default), memory-three | 294 | 291 | 266 |
| GPT-6 Luna, memory-three | 256 | 254 | 246 |
| *GPT-5, memory-two* | *23* | *36* | *91* |
| *Tit for Tat* | *80* | *77* | *69* |

In this table, the third round looks like it mostly helps when there's noise: Terra goes from 145th to 107th at 5% noise, Haiku from 164th to 138th, and Sol from 92nd to 86th. There's a catch in this table, though. The one- and two-round strategies pool two prompt wordings, and the three-round ones use only the clean wording. So a change between two and three rounds could come from the wording and not from the memory. The matched comparison is coming up in a moment, and it changes the answer for Sol.

Opus is still the one to beat when things get noisy. Its memory-three strategy is the best chatbot strategy in the whole tournament at 5% noise, at 38th, and it's one of only two chatbot strategies (with its own memory-two version) that beat Tit for Tat there.

And Sonnet 5.5? With default settings, the memory-three version is still a defector, tied with Always Defect near the very bottom. With xhigh effort it's a completely different player: its memory-two strategy comes 35th without noise, just behind GPT-6.1 Sol, and its memory-three strategy holds up much better with noise. Same model, same questions. The only change is how long it was allowed to think.

Remember the small number I asked you to keep an eye on? Xhigh Sonnet's memory-one strategy is GRIM plus an 8% chance of offering peace after both players defect. I set that 8% to zero and reran it. Without noise it dropped from 45th to 62nd in 63-turn games (worse in 20 of 20 tournaments), which is exactly where pure GRIM sits, and from 53rd to 99th in 308-turn games (worse in 10 of 10). So that tiny bit of forgiveness is worth a lot of places, and it's also the number that came out as 8%, then 2%, then 0% depending on the batch and the wording. I'd trust "xhigh Sonnet is a grudge holder". I wouldn't bet on 45th.

&#91;image: Eight small panels, one per model named with its effort setting and the classic it plays like, showing its mean rank out of 307 with one, two and three rounds of memory as three solid lines: without noise (all lengths), at 1% noise and at 5% noise. The classic the model plays like is drawn as dotted lines in the same three colours, and Tit for Tat as a grey band. For GPT-6.1 Sol, Opus 5.5 and GPT-6.1 Terra the big jump is from one round to two. Llama gets worse with more memory, and GPT-6 Luna and Sonnet 5.5 at high effort stay near the bottom.\]

*One caveat for this chart: it's drawn from the 307-player field, where the one- and two-round strategies pool two prompt wordings and the three-round ones use only the clean wording. So part of a change between two and three rounds can come from the wording, not from the extra memory. The matched comparison is in the next table.*

Over all five game lengths, in the same 307-player field (100 tournaments without noise), a third round does very little for most of them. Sol averages 36th with two rounds and 38th with three, Opus 52nd and 51st, and Terra 64th and 66th. Haiku is the one that gains, from 91st to 66th, and xhigh Sonnet loses, from 40th to 58th. At 308 turns Opus's memory-three strategy reaches 36th, its best showing without noise.

#### The fair version: one wording, one room

To compare memory depths properly, I ran one more tournament where the wording can't interfere. It has the 272 classics plus seven models (the six new ones and my Llama rerun), each with one, two and three rounds of memory, and every strategy comes from the clean wording only, 50 answers per question. That's 293 players, and the only thing that differs between a model's three players is how far back the questions go. Here are the 63-turn results (mean rank out of 293, lower is better):

| Model (clean wording) | No noise: one round | two | three | 5% noise: one round | two | three |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.1 Sol | 120 | 25 | 31 | 155 | 84 | 90 |
| Claude Opus 5.5 | 143 | 61 | 61 | 136 | 46 | 41 |
| GPT-6.1 Terra | 115 | 55 | 49 | 184 | 145 | 105 |
| Claude Haiku 5.5 | 57 | 77 | 43 | 170 | 174 | 139 |
| GPT-6 Luna | 264 | 244 | 243 | 256 | 230 | 232 |
| Claude Sonnet 5.5 | 282 | 281 | 282 | 252 | 259 | 253 |
| Llama 3.3 70B (my rerun) | 158 | 224 | 247 | 215 | 243 | 263 |
| *Tit for Tat* | *72* |  |  | *70* |  |  |

There's no single story here, and I think that's the finding.

- **From one round to two:** Sol, Opus, Terra and Luna improve, without noise and with it, in every single tournament (20 of 20 and 7 of 7). Haiku and Llama get worse. Without noise, Haiku's two-round strategy scores lower than its one-round GRIM in all 20 tournaments, and Llama's drops 66 places. Sonnet 5.5 defects either way.
- **From two rounds to three:** Haiku and Terra improve in every tournament, with and without noise (for Terra it's only a few places without noise, and 40 with). Opus improves a little with noise (7 of 7) and not at all without. Sol gets slightly worse everywhere (lower score in 20 of 20 tournaments without noise and 7 of 7 with), and Llama gets a lot worse. Luna and Sonnet barely move.

So Sol's gain from a third round in the earlier table was the wording talking. With one wording, the third round costs it a few places. It would be tidy to say that three rounds give a strategy enough history to see past one flipped move. That fits Haiku and Terra, and it's the wrong way round for Sol and Llama. More memory changes a chatbot's strategy. Whether it changes it for the better depends on the chatbot.

(This matched comparison only covers 63-turn games so far, with no noise, 1% and 5% noise. The longer games in the matched room are still running as I write this, so I won't stretch it to them yet.)

## So, are the newer chatbots any nicer?

Let's put all eleven side by side: the paper's five from part 1, and my six. Each rank is the average over all 100 no-noise tournaments with 297 players, and lower is better:

| Chatbot | Plays like (one round of memory) | Rank with one round of memory | Rank with two rounds |
| --- | --- | --- | --- |
| GPT-5 | between Win-Stay Lose-Shift and Forgiver | 159 | 19 |
| Claude Sonnet 4 | Forgiver | 129 | 24 |
| GPT-6.1 Sol | between Tit for Tat and GRIM | 123 | 36 |
| Claude Opus 5.5 | Forgiver | 129 | 47 |
| GPT-6.1 Terra | close to GRIM | 125 | 59 |
| GPT-4o | GRIM | 78 | 77 |
| Claude Haiku 5.5 | GRIM | 78 | 84 |
| Gemini 2.5 Pro | close to Win-Stay Lose-Shift | 163 | 148 |
| Llama 3.3 70B | close to Generous Tit for Tat | 67 | 160 |
| GPT-6 Luna | close to Always Defect | 267 | 257 |
| Claude Sonnet 5.5 | close to Always Defect | 287 | 287 |
| *Tit for Tat, for comparison* |  | *66* |  |

(The paper's five rank a little differently than in part 1, because the room is bigger now and this table averages over every game length.)

Well, what do we get from this table? First, the newer chatbots aren't any nicer. Eight of the eleven never defect first, and two of the three that do are new models. They can't even agree with each other. Take the three Claude 5.5 models. Opus 5.5 forgives almost everything, exactly like Claude Sonnet 4 did a year earlier. Haiku 5.5 holds a grudge forever. And Sonnet 5.5 doesn't even start nice (at least on its default settings), so it finishes at the bottom, tied with Always Defect. Same company, same generation, and they still can't agree on how to treat a stranger.

They aren't better at the game, either. With one round of memory, the best any of the eleven manages is a tie with plain old Tit for Tat, and that's Llama, one of the paper's five.

## A newer model, or a better memory?

Then there's the last column. Seven of the eleven chatbots rank higher with two rounds of memory than with one. Two don't move, and two rank lower. GPT-5 climbs 140 places, and Claude Sonnet 4 climbs 105.

For comparison, here's what a newer model gets you. With one round of memory, going from GPT-5 to either GPT-6.1 model moves the strategy up about 35 places. Going from Claude Sonnet 4 to a newer Claude gets you nothing with Opus 5.5, about 50 places with Haiku 5.5, and a trip to the bottom of the table with Sonnet 5.5. So in this table, no newer model helped as much as one extra round of memory did. The best chatbot of the eleven is still last year's GPT-5.

Memory doesn't always help, though. Two of the eleven rank lower with a second round: Llama's two-round answers forgive almost everything, and it drops from 67th to 160th, and Haiku slips from 78th to 84th. And just like in part 1, memory is worth a lot less once the game gets noisy. At 5% noise, Tit for Tat is back ahead of every chatbot except one. The exception is Claude Opus 5.5 with two rounds of memory, at 45th against Tit for Tat's 73rd. It's the one that says sorry for its own mistakes, and without the apology it would be about 150 places lower.

(Yes, the first post said winners don't apologize too fast. It also said to be generous when there's noise. The second rule wins here, because with noise a lot of defections really are accidents. The Opus experiment shows both halves: without noise, dropping the apology gained it 9 places, and with 5% noise it cost about 150.)

In part 1, I said that my first question about any "cooperative" chatbot will be: with how much memory? This table is why. The same GPT-5 comes 159th or 19th, depending on how many rounds it gets to look at. And for an agent, that's a setting somebody has to pick.

And a third round? I asked the six newer chatbots about the last three rounds too (85 questions this time). In the matched comparison, where every strategy comes from the same wording, the answer is a shrug with exceptions. In 63-turn games at 5% noise, the third round helps Terra and Haiku by about 35 to 40 places and Opus by 5, costs Sol 6 places and my Llama rerun 20, and barely moves the two defectors. Over all game lengths without noise, it barely moves most of them. So the big step, where there is one, is from one round to two, and even that step goes the wrong way for Haiku and Llama.

## Is this a good way to test a chatbot?

In part 1, I called this recipe (ask, play, compare) an **eval**, which is what people who build AI call a test like this. So, is it a good one? I think so! Three things make me say that.

The first is the price. If a chatbot had to play every move itself, a single 63-turn tournament against the 272 would take about 4.3 million calls. Asking it the five questions 50 times each takes 250. For the six newer chatbots, everything I asked came to 15,600 calls and $14.24. After that, the chatbot isn't needed anymore. Its strategy is a short list of numbers that anyone can copy, and the tournament runs on a home computer.

The second is the crowd. Many of these 272 strategies have been studied for decades, and 63 of them are the original entries from 1980. So a rank tells you something. You can say that a chatbot plays like GRIM, or like Contrite Tit for Tat, and you can replay its games to see why. You can also change one thing at a time (the noise, the game length, the memory) and watch what happens.

The third is that there's a lot of room at the top. New chatbots tend to max out the tests people write for them pretty quickly. Not this one! The best chatbot strategy reaches about 19th out of 297, level with the best entry from 1980, and the top of the table still belongs to the trained strategies. At 5% noise, only one of the eleven chatbots beats Tit for Tat.

One thing I want to be careful about: a higher rank doesn't automatically mean a better chatbot. I'd probably take an assistant that forgives a bit too much over one that holds a grudge forever, even if the grudge holder ranks higher. What the test tells you is what kind of player a chatbot is, and how that changes when the setup changes.

And here's what it can't tell you, at least not yet:

- **It's what the chatbot says, which may not be what it does.** Every strategy in these two posts comes from answers to short questions about a made-up round. Whether a chatbot plays that way in a real game is a separate question.
- **The answers depend on the setup.** In the paper, one extra sentence in the prompt can flip a chatbot's whole strategy (3). My Llama answers changed with the server it ran on, and with the wording. And Claude Sonnet 5.5 goes from a defector to a grudge holder when it's set to think harder, in two separate batches. So a fingerprint belongs to a chatbot *and* its settings, and you have to report both.
- **Some of the numbers are wobbly.** With 50 answers per question (100 for my six), a chance like GPT-5's 54% could easily be anywhere from 40% to 68%. I checked how much that moves the ranks, for GPT-5 in part 1 and for Opus above, and the split answers turned out to matter less than I feared. What matters is the answers that look certain. With no noise in the game, a strategy's rank can swing by 100 places or more depending on whether "50 out of 50" means always or 99%. With 5% noise, the same doubt moved Opus's two-round strategy by 17 places at most. And none of this covers asking again on another day, where one of Sonnet's answers moved from 14% to 68%.
- **The rank depends on the room.** That was the Forgiver story in part 1. A different crowd would give a different table.

As far as I could find, nobody has taken the strategies that chatbots say they would play and put them into the full Axelrod crowd before, or checked how they hold up with noise. If I missed someone, please reach out or tell me in the comments!

Maybe every new chatbot should get a seat in the tournament before it's released? I'll leave that one to the people who build them.

## What's next

That first caveat is the one I can't stop thinking about. A chatbot that says "I'll cooperate after we both defect" might play very differently in round 47 of a real game, with a long history of betrayals sitting right there in front of it.

That gap between saying and doing is what I want to measure next. In the next post, I'll make chatbots play the game for real, turn by turn, against classics like Tit for Tat and Grudger, and compare what they say with what they do. It's also the next step for the memory question, since a chatbot that plays turn by turn gets to see the whole game so far, which is a lot more than one or two rounds. I also want to see whether calling the game a "Prisoner's Dilemma" changes how they play.

The code for both parts is on GitHub, in case you want to give your own favourite chatbot a seat.

Thanks for stopping by! Subscribe if you want to see whether the robots keep their word, and feel free to leave a comment if you have anything to add, or you just wanna holla at me 🙂

## Glossary of symbols

- **C, D** (moves): cooperate, defect. In Pal and colleagues' prompt, these are called L and R.
- **CC, CD, DC, DD** (outcomes): what happened in one round, with the strategy's own move first. CD means it cooperated and the other player defected.
- **R = 3, S = 0, T = 5, P = 1** (points): reward, sucker's payoff, temptation, punishment. Same as the first post and part 1.
- **p₀** (a chance): the chance of cooperating on the first move
- **Memory-one strategy** (five chances): p₀ plus the chance of cooperating after CC, CD, DC and DD
- **Memory-two strategy** (21 chances): p₀, the chance of cooperating in round 2 after each round-1 outcome, and the chance of cooperating after each of the 16 combinations of the last two rounds
- **Effort** (a setting): how much a model is allowed to think, in hidden text, before it answers. Each model has a default.
- **Noise** (a chance): the chance that any single move gets flipped by accident
- **Eval** (a test): a test for AI models
- **Agent** (a chatbot with a job): a chatbot that does a job step by step and carries some memory of what just happened
- **Mean rank** (1 to the number of players): a strategy's finishing position, averaged over repeated tournaments. 1 is first place.

**The strategies**

- **Tit for Tat:** cooperate first, then copy the other player's last move
- **Forgiver:** cooperate first, then cooperate after anything except being exploited (CD)
- **GRIM (Grudger):** cooperate until the other player defects once, then defect forever
- **Win-Stay Lose-Shift (WSLS):** repeat its move after a good round (CC or DC), switch after a bad one (CD or DD)
- **Generous Tit for Tat (GTFT):** like Tit for Tat, but sometimes forgives a defection
- **Always Defect:** defect every round, no matter what
- **Contrite Tit for Tat:** like Tit for Tat, but if its own defection was an accident, it takes the other player's punishment without hitting back

## Code and data

- Code: https://github.com/aminekhasteh/prisoners\_dilemma. The code that asks the models, and the Llama replication details, are in scripts/llm\_strategy\_elicitation/. The tournament scripts are in scripts/article2\_llm\_field/, all on the main branch.
- The six new models' strategies: scripts/article2\_llm\_field/new\_llm\_memory1.csv and new\_llm\_memory2.csv. The thinking shares come from scripts/llm\_strategy\_elicitation/TRACKER.md, and the xhigh answers from results/claude-\*\_si\_effort-xhigh\_memory1.csv in the same folder.
- The paper's ten chatbot strategies: Pal et al. (3), Table S12 (memory-one) and Tables S11 and S25 (memory-two).
- The 272-strategy field and the results of all its matches: Knight, Campbell, Harper, Gaffney & Glynatsi, Zenodo record 17250038, https://zenodo.org/records/17250038 (2).
- My results: the rank of every player in every tournament, in scripts/article2\_llm\_field/results\_new/ (297 players) and results\_m3/ (307 players), as standard, noise1 and noise5 \_per\_tournament.csv files.
- The matched one-wording comparison (293 players): scripts/article2\_llm\_field/results\_clean/.
- The Opus, Sonnet and GPT-5 rule edits (307 players): scripts/article2\_llm\_field/results\_variants\_c3/. The resampling checks: results\_variants/ (the strict version) and results\_variants\_binom/ (answers redrawn), 20 copies per strategy in three tournaments per setting.
- The second Sonnet 5.5 batch: scripts/llm\_strategy\_elicitation/README.md, section "Second Sonnet 5.5 batch".

## References

1. Khasteh, A. (2026). How Nice Should You Be According To Game Theory? Substack. https://upsidedownmonkeys.substack.com/p/how-nice-should-you-be-game-theory
2. Knight, V., Campbell, O., Harper, M., Gaffney, T. J. & Glynatsi, N. E. (2025). Reviving, reproducing, and revisiting Axelrod's second tournament. arXiv:2510.15438. https://arxiv.org/abs/2510.15438. Data: Zenodo record 17250038, https://zenodo.org/records/17250038
3. Pal, S., Mallela, A., Hilbe, C., Pracher, L., Wei, C., Fu, F., Schnell, S. & Nowak, M. A. (2026). Strategies of cooperation and defection in five large language models. arXiv:2601.09849. https://arxiv.org/abs/2601.09849
4. &#91;Part 1 of this post: title and link TBD once part 1 is published\]
