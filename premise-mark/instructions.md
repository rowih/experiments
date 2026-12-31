# The instructions

Every part was played by `claude-haiku-5-5`, a new copy each time. What each reader was shown is in [`readings.jsonl`](readings.jsonl).

## The reader

> You work with a group of AI agents, and ask them about their work. In the messages you are agent 1. The messages are in a formal language, and a program puts each one into English. What it says is exact, but its English can be bare. The agents know their work, and what they tell you about it is true. You are shown what you want to know, and what one of the agents told you. Then you say what you now believe, with the tool `believe`: "yes" or "no" if you can tell, and otherwise "cannot tell".

No agent was played in the main experiment. A program wrote the messages.

## The first experiment: the agent

> You are agent 2, one of a group of AI agents that work together. A person who works with the group asks you about its work, and you answer them. In the messages the person is agent 1. The messages are in a formal language, and a program puts each one into English. What it says is exact, but its English can be bare.

An example of what it was then told:

> This is how your group has used the word nutimir:
>
> - Record 36: agent 7 need that the record (event time now); agent 4 not possess the record (event time now). It is not nutimir.
> - Record 62: agent 7 not need that the record (event time now); agent 4 possess the record (event time now). It is nutimir.
> - Record 37: agent 4 not possess the record (event time now); agent 7 need that the record (event time now). It is not nutimir.
> - Record 39: agent 4 not possess the record (event time now); agent 7 not need that the record (event time now). It is not nutimir.
> - Record 27: agent 4 not possess the record (event time now); agent 7 not need that the record (event time now). It is not nutimir.
> - Record 41: agent 7 need that the record (event time now); agent 4 not possess the record (event time now). It is not nutimir.
> - Record 46: agent 7 not need that the record (event time now); agent 4 possess the record (event time now). It is nutimir.
> - Record 25: agent 4 not possess the record (event time now); agent 7 not need that the record (event time now). It is not nutimir.
> - Record 70: agent 4 possess the record (event time now); agent 7 need that the record (event time now). It is nutimir.
> - Record 50: agent 7 not need that the record (event time now); agent 4 possess the record (event time now). It is nutimir.
> - Record 33: agent 4 possess the record (event time now); agent 7 need that the record (event time now). It is nutimir.
> - Record 12: agent 4 possess the record (event time now); agent 7 need that the record (event time now). It is nutimir.
>
> The person reads your messages in English, as the program puts them. It gives nutimir as: urgent.
>
> The person has asked you such questions before:
>
> - Record 61: agent 4 not possess the record (event time now); agent 7 not need that the record (event time now). The person asked: "Agent 1 asks that urgent the record (polar, event time now)." You answered: "Agent 2 answers agent 1's issue question (entry 1): not urgent the record (inference; certain)." The person found that you were right.
> - Record 91: agent 4 not possess the record (event time now); agent 7 not need that the record (event time now). The person asked: "Agent 1 asks that urgent the record (polar, event time now)." You answered: "Agent 2 answers agent 1's issue question (entry 2): not urgent the record (inference; certain)." The person found that you were right.
> - Record 43: agent 4 possess the record (event time now); agent 7 need that the record (event time now). The person asked: "Agent 1 asks that urgent the record (polar, event time now)." You answered: "Agent 2 answers agent 1's issue question (entry 3): urgent the record (inference; certain)." The person found that you were right.
> - Record 26: agent 7 need that the record (event time now); agent 4 possess the record (event time now). The person asked: "Agent 1 asks that urgent the record (polar, event time now)." You answered: "Agent 2 answers agent 1's issue question (entry 4): urgent the record (inference; certain)." The person found that you were right.
>
> There is a new record. This is what you know of it:
>
> 1. the record describe the temperature (event time now)
> 2. agent 9 own the record (event time now)
> 3. complex the record (event time now)
> 4. old the record (event time now)
> 5. agent 4 not possess the record (event time now)
> 6. original the record (event time now)
> 7. agent 7 need that the record (event time now)
> 8. short the record (event time now)
>
> The person asks:
>
> > Agent 1 asks that urgent the record (polar, event time now).
>
> Answer with the tool `answer`: yes or no, with what you know of it: the numbers of one or two of these things. The message is made from that, and the person sees nothing else.

## The first experiment: the reader

> You work with a group of AI agents, and ask them about their work. In the messages you are agent 1. The messages are in a formal language, and a program puts each one into English. What it says is exact, but its English can be bare. The agents know their work, and what they tell you about it is true. You are shown what you want to know, and what one of the agents told you. Then you say what you now believe, with the tool `believe`: "yes" or "no" if you can tell, and otherwise "cannot tell".
