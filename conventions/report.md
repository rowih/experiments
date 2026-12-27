# When agents invent new words, can outsiders understand them?

## What we asked, and why

Agents that work together for a long time may adapt their language to each other, until nobody else can follow it. That would be a problem for anyone who has to oversee them.

[Rowih](https://github.com/rowih/rowih), a formal language for AI agents, is meant to prevent this. Agents can make new words, but only from a public stock of roots and endings, so that a reader can work out a new word from its parts. We asked whether that really works. If a group of agents makes up words for things the language has no word for, can someone from outside the group understand them?

## What we did

Ten copies of a language model, `claude-haiku-5-5`, played 1,200 rounds of a naming game. The game is modelled on one by Ashery, Aiello and Baronchelli ([2025](https://doi.org/10.1126/sciadv.adu9368)). In each round, one agent described one of six ideas in Rowih, and another had to guess which it was. The ideas came from the agents' own world, such as a task that is passed on a second time, or a tool that gives an answer without having run.

Then we showed the group's messages to five readers who hadn't played: three new copies of the same model, GPT-5.5 and Gemini 2.5 Pro.

## What we found

- **The outsiders understood every message.** They chose the right idea 30 times out of 30, where guessing would give about 5.
- **The agents built their words from meaningful parts.** 80% of the messages used a word put together from existing ones, such as *record + true + not* for a stored result that is no longer true. The rest used words the language already had.
- **We can't say that the group developed words of its own by playing together.** The agents understood each other in 99% of the rounds from the very start, so they had little reason to adapt. They settled on a single word for only one idea of the six, and that may simply be the word this model prefers.

## What this means

**For AI safety.** Invented words don't have to be a secret code. If new words can be made only from public parts, an outsider with the right tools has a good chance of reading them. But a language can turn private in other ways. In [a later experiment](../brief-messages/report.md), agents that were forced to be brief did become hard for outsiders to follow. The cause was what they left out, not the words they made up.

**For Rowih.** The rule that new words must be built from public parts did its job here, though the test was an easy one. We see no reason to change it.

## How far to trust this

- The test was easy. The outsiders had a tool that explains the parts of each word in English, and only six ideas to choose from. We didn't ask them to say what a word means with no help.
- The 30 answers aren't independent. They cover six messages, and three of the five outsiders were copies of the same model.
- We planned the test for only one of the six messages, and added the other five after the game, before anyone had read them.
- The group was ten copies of one model, and we ran the game once.
- We also tried a harder version, with twelve ideas that are close to each other. It was still too easy. Agents who remembered earlier rounds understood each other in 118 of 120 rounds, and agents who remembered nothing in 58 of 60.

## Data and code

[`run.py`](run.py) plays the game, [`decode.py`](decode.py) tests the outsiders and [`analyse.py`](analyse.py) does the counting. [`transcripts/`](transcripts/) holds every round and call, and [`system-prompt.txt`](system-prompt.txt) is what every agent read. The toolchain was release 1.1.2.
