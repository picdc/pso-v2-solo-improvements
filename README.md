# Disclaimer

This repository contains my experimentations over a week to use AI in a context
out of work, to familiarize myself with agent coding, on a project that I
actually care for and without prior knowledge. I attempted to mod Phantasy Star
Online V2 (on Dreamcast), a game I played quite a lot when I was a teenager,
focusing on a better solo experience: teaming with NPCs, leverage death penalty
for solo playing, and having access to all the quests, and reorganized loot
table. For that I relied on two components:
- Aleron Ives' Enhancement Pack, a modded PSOv2 that already improves drop
  tables for Ultimate mode, with some QOL changes.
- newserv, a modern implementation of PSO servers, written in C++.

Considering I don't have experience with C++ (at the time of writing this
document), I leveraged the implementation of features to the agent. I can read
the code and understand it (I'm mainly an OCaml developer, with some expertise
in Rust and general knowledge in programming languages), so I'm not blindly
accepting the agent's solution. However, considering I don't know the codebase,
the solution are probably naive and not reusing the existing code properly.
There are also two SH4 patches: I can read assembly, though I have no knowledge
of reverse engineering code. For that, I followed the agent's "reasoning" and
direction. In particular, it couldn't use Ghidra autonomously, so I had to
intervene.

Now, the result: all the code is actually available in
[github.com/picdc/newserv](https://github.com/picdc/newserv), as a proof of concept. I
don't plan to propose them as-is as I don't want to merge LLM-produced code in
someone else's project, in particular the C++ code (for the SH4 patches, I'm
conflicted as I won't be able to reproduce them easily). I will eventually
rewrite all the features and propose them. What did I learn? The existence of
Ghidra, as a decompiler to reverse engineer existing code. How the LLM tried to
find the code gave me some indications how to redo it later.

I forced the LLM to document everything, so that any other agent or human could
read and understand (or disagree with) the reasoning behind every feature. It
also helped the agent retaining some knowledge on what it learnt, in particular
during reverse engineering sessions. All the scripts it wrote during the
experiments are also in the repo, though some early scripts might be missing.

In the end, I'm not satisfied with the result. Yes, the POC exists, I played
with it and enjoyed it. But I didn't write anything, I didn't learn much from
it, and I got sometimes frustrated with the agent pushing for a direction that I
foretold to be wrong, in particular during the reverse engineering sessions. You
can have a look at the "restock" document(s): it's not finished, without not
much learnt in the process. The agent made assumptions that somehow I couldn't
make it deviate from, as it couldn't follow my intuitions. Whether I'm not good
at directing LLMs or explaining ideas in general, that's up to the reader. If we
need to implement the tooling to "harness" LLMs and go in the right direction,
this will be a bottomless pit (I've read/heard people talking about formal
methods to harness and check LLMs code, and honestly I think this is
ridiculous). I'm still not convinced by agentic coding: it's fast for well
documented code (and believe me, newserv's documentations and notes are
miraculous, as they already explained everything that is needed), but for
non-trivial changes it takes time and effort, without learning anything in the
process. Good luck to those that will seriously rely on it, and good luck for
those that will come after the mess.

If you want to have a look at the project, then I suggest starting from
[project.md](project.md). Feel free to use it however you want, even reimplementing
it.

# Language

This README is in English. Most of the rest of the documentation
([project.md](project.md) and most of [docs/](docs/)) is in French.

# Files you must supply

This repository contains no game file, no memory dump and no player file. The
scripts expect them at these places, relative to the root of the repository:

| Path | What it is | Used by |
|---|---|---|
| `dumps/pso-ram*.bin`, `dumps/inv-T*.bin` | 16 MiB dumps of the main RAM, taken with Flycast and GDB (see [docs/inventory-ram-dump-procedure.md](docs/inventory-ram-dump-procedure.md)) | `pso-v2-find-*`, `pso-v2-inspect-dispatch`, `pso-v2-dump-vt15-context`, `diff-nol-*`, `find-*` |
| `data/npcplayerchar.dat` | `/PSO/NPCPLAYERCHAR.DAT` from the disc | `parse-npcplayerchar` |
| `cdi-work/` | tracks extracted from the Enhancement Pack CDI (see [docs/build-custom-cdi.md](docs/build-custom-cdi.md)) | `inject-offline-quest` |
| `newserv/` | a clone of newserv, built in `newserv/build/` | quest scripts, `pso-v2-loot-*` |

The other scripts take their files as arguments. The `.psochar` scripts work on
your own newserv player files: keep a backup.
