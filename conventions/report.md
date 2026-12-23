# Can outsiders read the words a population of agents invents?

Agents that adapt a shared code to one another may end with conventions no outsider can follow. [Rowih](https://github.com/rowih/rowih), a formal language for messages between agents, is meant to resist this: new words are built from a public stock of roots and suffixes, so that a reader can recover a word's meaning from its parts. We let a population of agents coin words for things the language has no word for, then asked models outside the population to read them.

## Findings

1. **Outsiders read the coined words.** Five hearers from three model families, none of which had played, matched the population's messages to the right concept in 30 of 30 choices, where chance is one in six.
2. **The agents built words rather than inventing arbitrary ones.** 80% of messages used a compound or derivation, such as *record + true + not* for a cached result that no longer holds. The rest used existing words.
3. **The experiment does not show that shared words emerge through use.** Speakers were understood in 99% of rounds from the start, so they had little reason to align. One concept of six settled on a single word. The model's own preferences could account for that, and there was no control to rule it out.

## Method

Ten instances of Claude Haiku 5.5 played 1,200 rounds of a naming game modelled on Ashery, Aiello and Baronchelli ([*Science Advances*, 2025](https://doi.org/10.1126/sciadv.adu9368)). In each round a speaker expressed one of six concepts in Rowih and a hearer chose among the six. Both then saw the outcome, and each agent remembered its last ten rounds. The concepts came from the agents' own world, for example a task delegated a second time, or a tool that answers without having run.

Afterwards, three new instances of Haiku 5.5, GPT-5.5 and Gemini 2.5 Pro each read one message per concept, in the population's commonest recent wording, and chose among the same six.

## Limits

- **The reading test was easy.** Hearers had the language's toolchain, which glosses each part of a word in English, and six candidates to choose from. They were not asked to say what a word meant unaided.
- **The 30 choices are not independent.** They cover six messages, and three of the five hearers are the same model. Only the message for the settled word was planned; the other five were added after the game and before any reading.
- **The population was ten copies of one model,** run once.
- **A harder version did not help.** In a later pilot with twelve closely related concepts, agents were understood in 118 of 120 rounds with a memory of earlier rounds, and in 58 of 60 without one. A later experiment found that [pressure to be brief](../brief-messages/report.md) does lead pairs of agents towards a private code.

## Data and code

[`run.py`](run.py) plays the game, [`decode.py`](decode.py) runs the reading test and [`analyse.py`](analyse.py) computes the measures. [`transcripts/`](transcripts/) holds every round and call, and [`system-prompt.txt`](system-prompt.txt) what every agent read. The toolchain was release 1.1.2.
