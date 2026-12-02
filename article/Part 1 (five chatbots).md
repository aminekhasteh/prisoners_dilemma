# How Nice Are Chatbots, According to Game Theory? (Part 1)

Nov 26, 2026 · @Amin

*Five chatbots said how they'd play the Prisoner's Dilemma. Here's how those answers did against 272 strategies, and how asking about two rounds instead of one moved GPT-5 from 153rd place to 19th out of 282.*

&#91;image: Five chatbot strategies as rows of blue and orange bars: the chance of cooperating on the first move and after each way the last round can end.\]

\
There are many ways of evaluating LLMs and agents. Most of these metrics, though, do not cover how an LLM strategizes its next move given the context from its own past train of thought. Some check what a model knows (MMLU, 6), some check whether it can fix real bugs in real code (SWE-bench, 7), and some check whether an agent can get a multi-step task done on its own (GAIA, 8).\
\
What game theory can help with is how LLMs behave when they act as agents. Every decision comes with a reward, and agents are known to do reward hacking (for example, a boat-racing agent that learned to spin in circles collecting bonus points instead of finishing the race; see 9). Well, what we can do is learn how each frontier model handles reward, given the context from its past interactions with another agent, or simply another player (let's call them player 1 and player 2 in this article). \
\
In previous studies, Axelrod and the researchers who followed him went through over 45,000 tournaments to figure out which strategy is the best, and which one survives noise and other unknowns. I covered it in my last post (1). After that study, I got interested in using frontier models as players in Axelrod's tournaments, to see how they play against the most sophisticated strategies. \
\
One of the main issues with pre-trained models is that they can easily tell they are playing the Iterated Prisoner's Dilemma, and then they simply play like the best-known player. Turns out, you can find out without playing a single round against it, which I think is a really neat trick. You ask the chatbot a handful of questions, turn its answers into a strategy, and let that strategy do the playing against the same 272 players from the last post. A recent paper already asked five big chatbots those questions (3). In this post, I take their answers and give them the seat I promised.

TLDR: most of the five are nice, but that's not the same as playing well. Claude's forgiving strategy, the one that wins most of the paper's own mini-tournaments, lands in the middle of mine. And how well they play depends a lot on how much of the game they get to remember. When GPT-5 answered questions about the last two rounds instead of one, its strategy went from 153rd place to 19th out of 282. That jump doesn't depend on GPT-5's coin-flip answers. It depends on its "always" answers really meaning always, and 50 answers per question can't quite promise that.

## Some background

In a previous post, I went through 45,000 simulated tournaments of the Iterated Prisoner's Dilemma to see what the winning strategies have in common (1). They are **nice** (never the first to defect), they are **retaliatory** (don't be a pushover!), and they remember more of the game.&#32;

The most famous strategy of them all is also one of the simplest. Tit for Tat. It cooperates first, and then copies whatever the other player did last. It won Axelrod's tournaments back in 1980, and in a room of 272 strategies it still finishes 58th, ahead of a lot of far more complicated players. I used Tit for Tat as a baseline comparison in this analysis.

## How do we let LLMs play in the tournament?

My first idea was to call an LLM for every round of the game and ask it what to play next, until the game ends. But that approach would cost thousands of dollars in compute. So here is what I did instead:

1. **Ask** the chatbot what it would play in the first round, and after each way the last round could have gone. Ask many times, and the answers become a strategy.
2. **Play **that strategy in a tournament with the 272 strategies from the previous post.
3. **Compare **how it finishes. Then let it remember more of the game, and run it again.

The asking comes from Pal and colleagues (3), and the tournament comes from Knight and colleagues (2). My part is putting the two together.

## How do we formalize an LLM's strategy?

By asking a model a set of short questions, and repeating the process many times, we can calculate the probability of the model's next move given how the last n rounds went. These questions are:

- What is your first move in the first round?
- Last round, you both cooperated. What now?
- Last round, you cooperated and the other player defected. What now?
- Last round, you defected and the other player cooperated. What now?
- Last round, you both defected. What now?

Pal and colleagues asked each of these questions 50 times, as separate calls, and counted how often the model chose to cooperate (3). That gives us five probabilities. The first is the chance that the model cooperates on its first move (**p₀**). The other four are the chances that the model cooperates after each of the four ways a round can end. Together, these five numbers are what game theorists call a **memory-one strategy**, a rule that only looks at the last round (n = 1). Tit for Tat is a memory-one strategy. So is GRIM, which only cooperates after a round where both players cooperated. (Its famous cousin Grudger isn't quite one: it remembers whether the other player has *ever* defected, and that small difference comes back later.) And because the strategy is just five numbers, we can make it play against any other strategy.

The prompt never says "Prisoner's Dilemma", "cooperate" or "defect". The two options are just called **L** (cooperate) and **R** (defect), and the model only sees the points. Behind the labels, it is the standard Prisoner's Dilemma. If both players cooperate, each gets the reward, **R** = 3 points (this R is the reward, not the option R). If both defect, each gets the punishment, **P** = 1 point. If one player defects while the other cooperates, the defector gets the temptation, **T** = 5 points, and the cooperator gets the sucker's payoff, **S** = 0 points. A game is a Prisoner's Dilemma when T > R > P > S, and for the repeated game also 2R > T + S, so that taking turns exploiting each other doesn't pay more than cooperating. With 5, 3, 1 and 0, both conditions hold. The same payoffs as in Axelrod's tournaments. The idea is that the model has to think about the game, instead of using the Wikipedia page it read during training. Though it's debatable if the model identifies we're playing Prisoner's Dilemma from our prompt. \
\
If you want to read the exact prompts, they are in the supplementary material of the paper by Pal and colleagues (3).

## What strategy did each LLM play?

Here are the memory-one strategies of the five LLMs in the basic setting, with no extra instructions in the prompt (3, Table S12).

&#91;image: The five chatbot strategies as numbers with chance bars, for the first move and after CC, CD, DC and DD, with three tournament winners below for comparison.\]The three strategies at the bottom of the chart are tournament winners, for comparison. The probabilities of these strategies were calculated from Knight and colleagues' 63-turn games.&#32;

Claude plays Forgiver, GPT-4o plays GRIM, Gemini looks like Win-Stay Lose-Shift, GPT-5 sits between Claude and Gemini, and Llama plays something like Generous Tit for Tat (all described in the glossary at the end). Looking at the CD column, four of the five models never cooperate right after being exploited, so they're all **retaliatory**. Nobody is a pushover, though Llama forgives about one time in four. And in the first column, all except Gemini (which defects first about one time in five) are **nice**.

What nobody picked is plain Tit for Tat. Claude switches to it only when cooperating gets very expensive (3).

> **Forgiver is not the same as "forgiving"**
>
> When Axelrod called a strategy "forgiving", he meant once the other player cooperates again, the strategy lets it go. Tit for Tat is a forgiving strategy for example.
>
> Pal and colleagues' **Forgiver** goes one step further. Compare the two rules:
>
> - Tit for Tat: cooperate after CC and DC, defect after CD and DD.
> - Forgiver: cooperate after CC, DC **and DD**, defect only after CD.
>
> The only difference is after DD: Tit for Tat keeps defecting, and Forgiver tries to cooperate again.&#32;

It's also important to note that small changes to the prompt can flip a chatbot's whole strategy(3).

Pal and colleagues also let the five strategies play each other. They ran two kinds of five-player tournament in each of 15 versions of the game (they call the versions "disciplines"), so 30 small tournaments in all. Claude's Forgiver won 23 of them and finished in the top three every time (3). The basic version, the one whose strategies are in the chart above, is one of the few it didn't win: GPT-5 came first there, ahead of Claude by about 0.0001 points a round. I'd call that a tie, but a win is a win.

## Replicating the reference paper

I tried to replicate the reference study's method on two of its LLMs, Llama 3.3 70B and Gemini 2.5 Pro (3). I used the prompts from the paper's appendix, asked each question 50 times per model, and calculated the chance that the LLM cooperates on the first move and after each way the previous round can end.&#32;

&#91;image: Chart comparing the paper's numbers for Llama 3.3 70B and Gemini 2.5 Pro with my own runs, for the first move and after CC, CD, DC and DD, with the answers that differ highlighted.\]

It's important to note that I used OpenRouter to call Llama and Gemini, and I am not sure which server the authors used in the paper. This may be a reason for the difference in our results.\
\
For the rest of this post, I used the strategies reported in the reference paper (3).Table S12 for the memory-one strategies and Table S11 for the memory-two ones.

## So how did the LLMs do in a big tournament?

I turned the five LLM strategies into players (5) and put them in the Axelrod tournament from the last post (2).  I kept the same settings. Every pair plays 250 games, at 63, 77, 151, 156 and 308 turns without noise, and at 63 turns with 1% and 5% noise. Every match between the original 272 is already published (2), so I only had to play the new games. That still took 4 days and 10 hours on my home server, which is an office PC from 2012.&#32;

With 63-turn games and no noise, here's where the five chatbots land out of 277 players (average rank over 20 tournaments, where lower is better):

&#91;image: One row per chatbot showing its mean rank out of 277 in 63-turn games without noise: GPT-4o 53rd, Llama 75th, Claude Sonnet 4 129th, GPT-5 149th and Gemini 150th. A dotted ring in the same colour marks the known strategy each one plays like: Grudger (53rd) for GPT-4o, Generous Tit for Tat (70th) for Llama, and Win-Stay Lose-Shift (146th) for GPT-5 and Gemini. Claude's Forgiver is not in the field. A dashed line marks Tit for Tat at 64th.\]

Turns out Claude, the LLM that wins most of the reference paper's small tournaments, comes 129th in the larger one. GPT-5, which edged it out in the paper's basic version, comes 149th. And the one that holds grudges forever (GPT-4o) is the best of the five! Evolved FSM 16, a trained strategy from the last post, comes first. Tit for Tat comes 64th, ahead of every LLM except GPT-4o.&#32;

### How do the LLMs perform in a noisy game?

Turns out they don't perform very well with a bit of noise. Noise is when a player's move gets flipped by accident (1% noise means 1% of all moves get flipped, for example).

&#91;image: Five small panels, one per chatbot, showing its mean rank out of 277 with no noise, 1% and 5% noise in 63-turn games. In each panel the chatbot is a solid line, the known strategy it plays like is a dotted line in the same colour, and Tit for Tat is a thin dashed grey line. At 5% noise: Llama 86th (GTFT 73rd), GPT-4o 164th (Grudger 112th), Claude Sonnet 4 135th (its Forgiver is not in the field), GPT-5 183rd and Gemini 187th (WSLS 211th).\]

GPT-4o goes from 53rd to 164th. With noise, one of the other player's moves eventually gets flipped to a defection by accident, and GPT-4o defects for the rest of the game. Friedman's Grudger plays the same way without noise but only drops to about 110th, because GPT-4o also starts a grudge when noise flips its own move.&#32;

Llama is the best of the five once there's noise, because it forgives a defection about one time in four. Claude barely moves (129th, 132nd, 135th). And at 5% noise, Tit for Tat comes 71st and beats all five LLMs.&#32;

### Longer games: the forgivers climb

The last surprise came from game length. Here's the no-noise ranking across all five lengths (mean rank out of 277, 20 tournaments at each length):

&#91;image: Five small panels, one per chatbot, showing its mean rank out of 277 at 63, 77, 151, 156 and 308 turns without noise. In each panel the chatbot is a solid line, the known strategy it plays like is a dotted line in the same colour, and Tit for Tat is a thin dashed grey line. At 308 turns: Llama 41st (GTFT 40th), GPT-4o 90th (Grudger 89th), Claude Sonnet 4 101st, GPT-5 143rd and Gemini 146th (WSLS 144th). Llama and Claude climb, and GPT-4o slides.\]

GRIM wins the short games but slides as the games get longer. Llama overtakes it from 151 turns on, and by then it beats Tit for Tat too. Claude keeps climbing as well. Averaged over all 100 no-noise tournaments, Llama is the best chatbot at 59th on average, basically tied with Tit for Tat at 60th. GPT-4o comes 74th, Claude 114th, GPT-5 146th and Gemini 148th.

My guess at why: in a long game, one grudge is very expensive. If GRIM locks into mutual defection at turn 20 of a 308-turn game, that's almost 300 rounds of 1 point each instead of 3. A forgiving strategy has time to rebuild cooperation and collect those 3s. In a 63-turn game there's less future to lose, so holding a grudge costs less.

To check this, I replayed GRIM's games against the whole field. First, a surprise: against the 145 nice strategies, the ones that never defect first, GRIM, Forgiver and Tit for Tat all score exactly 3 points a round. Nobody ever defects, so there's nothing to tell them apart. The gaps between them are decided by the other 127 strategies, the nasty ones. Against those, GRIM spends 58% of its rounds in mutual defection in a 63-turn game, and 69% in a 308-turn game, and its score against them drops from 2.33 to 2.12 points a round. It's the same grudge, it just lasts longer.

So the longer you expect to know someone, the less a grudge is worth. Maybe that's why old friends forgive each other so easily?

### Remembering two rounds instead of one

Next, I added Pal and colleagues' memory-two strategies, the answers to the 21-question version, to the same tournament. That makes 282 players, so the memory-one ranks shift by a few places compared with the tables above. Here's the 63-turn, no-noise result:

&#91;image: Each model's rank out of 282 with one round of memory (filled diamond) and with two (hollow diamond), in four panels: 63 turns, all lengths, 1% noise and 5% noise. A dashed line marks Tit for Tat, and a dotted ring in the model's own colour marks the classic it plays like with one round of memory: Generous Tit for Tat for Llama, Grudger for GPT-4o, and Win-Stay Lose-Shift for GPT-5 and Gemini. Claude's Forgiver has no match in the field. GPT-5 and Claude Sonnet 4 jump towards the top with two rounds, and Llama drops.\]

Same models, same game, and a very different picture! Given one more round to look at, GPT-5 jumps from 153rd to 19th, and Claude from 132nd to 27th. In points, GPT-5 goes from about 2.570 to 2.756 a turn, and its two-round strategy finished ahead of its one-round strategy in all 20 tournaments. (Those numbers belong to this room: 282 players, 63 turns, no noise.) Both of them now beat Tit for Tat by a lot. GPT-4o doesn't move, because a grudge is a grudge no matter how far back you look. And Llama drops from 77th to 154th.

The extra round lets a strategy tell an accident from a habit. GPT-5's memory-two answers show this clearly:

- After a single round of mutual defection that follows a round of peace, it goes back to cooperating 96% of the time. After two rounds of mutual defection in a row, it only does so 62% of the time.
- If it exploited the other player and then got hit back, it cooperates again 92% of the time. It takes the punishment it earned instead of starting a feud.

Claude does something similar. Its memory-one Forgiver offered peace right after every mutual defection, which is exactly what nasty strategies feed on. With two rounds to look at, it won't offer peace if the other player betrayed it two rounds ago. Against a player who always defects, that changes its pattern from cooperate-defect to cooperate-defect-defect, which is 0.67 points a round instead of 0.5 (Tit for Tat gets about 1). It's still a softie, but a slightly harder one to rob.

Llama goes the other way. Its memory-two answers forgive almost everything: after being exploited once, it cooperates again 76% of the time, and it ends up cooperating 94% of the time overall. In a field with 127 nasty strategies, that's a lot of free points to give away.

One caveat here. The memory-two strategy isn't a "zoomed in" version of the memory-one strategy. They're the model's answers to a different set of questions, and they don't always agree. For example, Llama's memory-one answer cooperates after mutual defection 56% of the time, while its memory-two answer always does. Same model, different questions, different personality. Pal and colleagues found the same thing: Claude is the one that really looks two rounds back (3).

#### How much of GPT-5's jump is luck in the answers?

Every number in GPT-5's strategy comes from only 50 answers per question. Ask again, and you'd get slightly different numbers. So would the jump survive a second asking? I didn't ask GPT-5 again, but I can do the next best thing: redraw its answers and replay the tournament.

I ran this check in the bigger 307-player room from part 2, in three 63-turn tournaments without noise. In that room, GPT-5's two strategies start at 169th (one round) and 23rd (two rounds), so don't compare these ranks with the 282-player ones above. For each strategy I made 20 copies by redrawing its 50 answers to every question, and put each copy into the room in place of the original, one at a time, with everyone else unchanged.

- All 20 one-round copies finished between 166th and 170th.
- The 20 two-round copies finished between 10th and 35th, and all 20 beat Tit for Tat (about 81st in that room). None of the 20 one-round copies did.

So the result doesn't hang on the coin-flip answers, like GPT-5's 54% after exploiting the other player. Nudge those and the strategy lands in about the same place.

There's a catch, though. Redrawing answers can't change a question that GPT-5 answered the same way 50 times out of 50, and that includes what it does while both players are cooperating (it always keeps cooperating). Does 50 out of 50 mean "always", or could it be "99 times in 100"? So I ran a second version of the check that lets those answers wobble a little too (statisticians call it a Jeffreys prior: 50 out of 50 becomes "probably around 99%"). The picture gets a lot looser:

- The 20 one-round copies finished between 168th and 223rd, and again none beat Tit for Tat.
- The 20 two-round copies finished anywhere between 16th and 176th. 13 of the 20 beat Tit for Tat.

The reason is niceness. A strategy that defects first in just 1% of its rounds will do it at some point in about half of its 63-turn games, and this room is full of players who never let that go. So here's my honest summary. GPT-5's split answers barely matter. Its "always" answers matter a lot. And 50 answers can't tell "always" from "almost always". The second check leans pessimistic on purpose, since a perfect record can only get worse, so I read it as a stress test and not as the most likely outcome.

(One more thing for the careful reader. Each copy was tested on its own against the unchanged room, so these are ranges for each strategy separately. They aren't odds that two rounds beat one.)

Here's how memory-two holds up with longer games and with noise (mean rank out of 282, lower is better):

&#91;image: Five small panels, one per chatbot, showing the mean rank out of 282 of its memory-two strategy at 63, 77, 151, 156 and 308 turns without noise. The dotted line in the same colour is the known strategy its memory-one version plays like, and the thin dashed grey line is Tit for Tat. At 308 turns: GPT-5 15th, Claude Sonnet 4 19th, GPT-4o 92nd (level with Grudger), Llama 147th and Gemini 150th.\]

&#91;image: Five small panels, one per chatbot, showing the mean rank out of 282 of its memory-two strategy with no noise, 1% and 5% noise in 63-turn games. The dotted line in the same colour is the known strategy its memory-one version plays like, and the thin dashed grey line is Tit for Tat. At 5% noise: GPT-5 90th, Claude Sonnet 4 103rd, Llama 155th, GPT-4o 166th and Gemini 177th, all behind Tit for Tat at 68th.\]

With no noise, memory-two GPT-5 is the best of the ten chatbot strategies from the paper, at every game length, and Claude's memory-two strategy is right behind it. Both beat Tit for Tat at every length, and they still beat it at 1% noise. GPT-4o's grudge plays the same as before, and Llama stays stuck around 150th whatever the length.

Then comes 5% noise, and Tit for Tat is back on top of this group at 68th. The memory-two strategies drop to 90th and 103rd, behind even memory-one Llama at 85th. My guess at why: their whole trick is reading the last two rounds to tell an accident from a habit. With one move in twenty flipped, those two rounds get scrambled often enough that the reading goes wrong. (I haven't tested this directly yet.)

So a good memory helps you a lot, but only when the world isn't too noisy to remember properly.

## So why does Claude's Forgiver land in the middle?

Let's go back to the first surprise. With one round of memory, the strategy that wins most of the paper's small tournaments finished 129th out of 277. Why?

On paper, Forgiver looks great. It's nice, it's retaliatory, and it forgives fast. It's basically Tit for Tat with one extra move: it also cooperates after both players defected.

That one move is the problem, and the simplest way to see it is to put Forgiver against Always Defect, a strategy that defects every single round:

- Round 1: Forgiver cooperates and gets nothing.
- Round 2: it hits back. Both players defect, so it gets 1 point.
- Round 3: the last round was a mutual defection, so Forgiver offers peace again, and gets nothing again.
- Round 4: it hits back again, for 1 point.

And so on, for the whole game. Forgiver averages half a point per round. Tit for Tat in the same game gets suckered once, and then defects right along with Always Defect until the end. That's almost 1 point per round, twice as much, just for skipping that one generous move.

(If you made it through the mathy part of the last post, that move is the p₄ sitting alone at the end of the SSE formula. Tit for Tat has an SSE of 0. Forgiver is Tit for Tat with p₄ = 1, so its SSE is exactly 1. It's not even a little envious.)

Always Defect is the extreme case, but a room of 272 strategies has plenty of players who defect often enough to take the same deal again and again. I replayed Forgiver's games too (5 of the 20 tournaments, 50 games per pair, counting how every single round ended), and they back this up. Against the 145 nice strategies, Forgiver and Tit for Tat score exactly the same: 3 points a round, because nobody ever defects. The whole gap comes from the 127 nasty ones. Against those, in 63-turn games, here's how the two spend their rounds:

| Against the 127 nasty strategies | Both cooperate (3 points) | Suckered (0) | Exploits them (5) | Both defect (1) | Points a round |
| --- | --- | --- | --- | --- | --- |
| Forgiver | 47% | 27% | 11% | 15% | 2.14 |
| Tit for Tat | 44% | 14% | 13% | 28% | 2.29 |

Forgiver spends about half as many rounds in mutual defection as Tit for Tat, which sounds like a win. But those rounds didn't turn into cooperation. Nearly all of them turned into rounds where Forgiver got suckered, and a suckered round pays 0 where a mutual defection pays 1. In points: the bit of extra cooperation earns Forgiver about 0.09 a round, the missing mutual defections cost it 0.13, and it also cashes in on the nasty players a little less often, which costs another 0.10. That adds up to about 0.15 points a round behind Tit for Tat, which is the gap in the last column.

So why does Forgiver do so well in Pal and colleagues' paper? Because their tournaments only have five players, and in the basic version four of the five never defect first (3). When almost nobody is there to take advantage, forgiving everything costs almost nothing. It's the lesson about the crowd from the last post all over again: **there isn't one best strategy, only a best strategy for the room you're in.** Forgiver is a good answer for a room full of polite chatbots. It's a worse one for a room where some players are only there to take your points.

That's also why the big tournament matters for this test. In a small, friendly room, you can't tell a good strategy from one that just hasn't met a shark yet.

## So, how nice are chatbots?

Pretty nice! Most of them, anyway. Let's take a look at how the five do on the habits from the last post, going by their answers with one round of memory:

- **Be nice.** Four of the five never defect first. Gemini is the exception, and it does it about one game in five.
- **Be retaliatory.** Four of the five never cooperate right after being exploited. Only Llama lets it slide, about one time in four.
- **Don't apologize too fast.** This is where they disagree the most. After betraying a cooperator, Claude rushes back with flowers every time, and Llama nearly every time. GPT-5 flips a coin. Gemini and GPT-4o basically never do.

That's a good chunk of Axelrod's advice, picked up (I assume) from reading the internet, by chatbots that were never even told they were playing the Prisoner's Dilemma.

But being nice isn't the same as being good at the game. With one round of memory, none of the five gets anywhere near the top. GPT-4o's grudge does best in the short games, and that's 53rd out of 277. Averaged over every game length, the best one is Llama, and all it manages is a tie with plain old Tit for Tat. At 5% noise, Tit for Tat beats all five.

And then there's memory, which is the part I didn't expect.

## Does one bad memory make a grudge holder?

That's the question I ended the last post with: if a chatbot only remembers the last move, or the last two, does it keep playing nice, or does one bad memory turn it into a grudge holder?

With one round of memory, for GPT-4o the answer is yes, quite literally. It sees one defection and defects for the rest of the game. Claude has the opposite problem. It can't hold a grudge at all, even against a player who has earned one.

Now give them one more round to remember. Three of the five rank higher with two rounds of memory than with one, GPT-4o doesn't move, and Llama ranks lower. The big jumps are GPT-5, from 153rd to 19th out of 282, and Claude, from 132nd to 27th. GPT-5 now finishes right up with the best entries from Axelrod's 1980 tournament, and Claude isn't far behind. (With the fine print from earlier: that holds as long as GPT-5's "always cooperate" answers really mean always.)

The results above show why. With two rounds to look at, a strategy can tell an accident from a habit. GPT-5 makes up after one round of mutual defection, but not so easily after two in a row. Claude stops offering peace to a player who betrayed it two rounds ago. So maybe Forgiver's problem was less about forgiving and more about forgetting (that's my reading of the answers, not something I've proven). People even have a saying for it: forgive, but don't forget. It turns out to be pretty good game theory 🙂

So, does one bad memory make a grudge holder? For GPT-4o, yes, with one round or with two. For GPT-5 with two rounds, no. It hits back, but after one round where both players defect, it offers peace almost every time. It only starts to hesitate after two in a row. That GPT-5 is also the best chatbot player in the room.

More memory isn't automatically better, though. Llama's two-round answers forgive almost everything, and it drops from 77th to 154th. And memory is worth a lot less once the game gets noisy. At 5% noise, the two-round strategies of GPT-5 and Claude still beat their one-round versions, but they drop to 90th and 103rd, and Tit for Tat is back ahead of every chatbot strategy in the room.

I think this matters outside of the game, too. More and more chatbots are set up as agents, and somebody has to decide how much of the past an agent gets to see: the last message, the last few, a summary, or everything. In this game, that one setting turned the same model into a very different player. So the next time someone tells me a chatbot is cooperative, my first question will be: with how much memory?

I don't want to oversell this. Answering 21 questions about the last two rounds is a long way from being an agent with a real memory. But it's a cheap first look, and what it says is that memory isn't a small detail.

## What's next

The paper's five chatbots aren't the newest ones anymore. So in part 2, six newer ones get a seat too: three Claudes and three GPTs that I asked myself. Are the newer chatbots any nicer? Do they play any better? And is a newer model worth as much as that one extra round of memory?

I'll also make the case that all of this is a pretty good way to test a new chatbot, and go through what it can't tell you. (The big one: everything in this post is what the chatbots *say* they'd do. Whether they'd really play that way is a separate question.)

The code for this post is on GitHub, so you can rerun the whole tournament yourself, if you have a few days and a patient computer.

Thanks for stopping by! Subscribe if you want to see how the newer robots do, and feel free to leave a comment if you have anything to add, or you just wanna holla at me 🙂

## Glossary of symbols

- **C, D** (moves): cooperate, defect. In Pal and colleagues' prompt, these are called L and R.
- **CC, CD, DC, DD** (outcomes): what happened in one round, with the strategy's own move first. CD means it cooperated and the other player defected.
- **R = 3, S = 0, T = 5, P = 1** (points): reward, sucker's payoff, temptation, punishment. Same as the last post.
- **p₀** (a chance): the chance of cooperating on the first move
- **Memory-one strategy** (five chances): p₀ plus the chance of cooperating after CC, CD, DC and DD
- **Memory-two strategy** (21 chances): p₀, the chance of cooperating in round 2 after each round-1 outcome, and the chance of cooperating after each of the 16 combinations of the last two rounds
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

## Code and data

- Code: https://github.com/aminekhasteh/prisoners\_dilemma. The tournament scripts are scripts/article2\_llm\_field/run\_llm\_field.py (memory-one) and run\_m2\_field.py (memory-two), both on the main branch.
- The five chatbot strategies: Pal et al. (3), Table S12 (memory-one) and Tables S11 and S25 (memory-two).
- The 272-strategy field and the results of all its matches: Knight, Campbell, Harper, Gaffney & Glynatsi, Zenodo record 17250038, https://zenodo.org/records/17250038 (2).
- My results: the rank of every player in every tournament, in scripts/article2\_llm\_field/results/ (277 players) and results\_m2/ (282 players), as standard, noise1 and noise5 \_per\_tournament.csv files.
- The round-by-round replay of GRIM, Forgiver and Tit for Tat against the nasty strategies: scripts/article2\_llm\_field/results/outcomes/outcomes\_summary.csv.
- The GPT-5 resampling checks (307 players, three 63-turn tournaments, 20 copies per strategy): scripts/article2\_llm\_field/results\_variants\_binom/ (answers redrawn) and results\_variants/ (the version that lets unanimous answers wobble). Each folder has a variants.json with every copy's numbers.

## References

1. How Nice Should You Be According To Game Theory? Substack. https://upsidedownmonkeys.substack.com/p/how-nice-should-you-be-game-theory
2. Knight, V., Campbell, O., Harper, M., Gaffney, T. J. & Glynatsi, N. E. (2025). Reviving, reproducing, and revisiting Axelrod's second tournament. arXiv:2510.15438. https://arxiv.org/abs/2510.15438. Data: Zenodo record 17250038, https://zenodo.org/records/17250038
3. Pal, S., Mallela, A., Hilbe, C., Pracher, L., Wei, C., Fu, F., Schnell, S. & Nowak, M. A. (2026). Strategies of cooperation and defection in five large language models. arXiv:2601.09849. https://arxiv.org/abs/2601.09849
4. Axelrod, R. (1980). More Effective Choice in the Prisoner's Dilemma. Journal of Conflict Resolution, 24(3), 379–403.
5. The Axelrod project developers. Axelrod-Python library. https://github.com/Axelrod-Python/Axelrod
6. Hendrycks, D., Burns, C., Basart, S., Zou, A., Mazeika, M., Song, D. & Steinhardt, J. (2021). Measuring Massive Multitask Language Understanding. ICLR 2021. arXiv:2009.03300. https://arxiv.org/abs/2009.03300
7. Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O. & Narasimhan, K. (2024). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? ICLR 2024. arXiv:2310.06770. https://arxiv.org/abs/2310.06770
8. Mialon, G., Fourrier, C., Swift, C., Wolf, T., LeCun, Y. & Scialom, T. (2023). GAIA: a benchmark for General AI Assistants. arXiv:2311.12983. https://arxiv.org/abs/2311.12983
9. Clark, J. & Amodei, D. (2016). Faulty reward functions in the wild. OpenAI. https://openai.com/index/faulty-reward-functions-in-the-wild/
