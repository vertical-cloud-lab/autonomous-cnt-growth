# Debrief: impromptu meeting with Rob Davis and Brian Jensen (2026-12-08)

A voice memo Sterling recorded right after the meeting (Pixel Recorder, 15:56 MT, 10 min 22 s). This is
the **context- and intent-corrected** text, made from two machine transcripts that agree closely:
Recorder's own on-device transcript ([`recorder-transcript.txt`](recorder-transcript.txt)) and a quick
faster-whisper `large-v3-turbo` pass ([`whisper-turbo-quick.txt`](whisper-turbo-quick.txt)). A careful
`large-v3` pass and a second correction were handed to an `@claude` run; see the README in this
folder.

Fillers and false starts are removed and sentences are repaired, but nothing is added. Each
`[bracketed]` item is a best guess, listed in the table at the end. Timestamps point into the audio.

---

**[00:00]** We just got off an impromptu meeting with Rob Davis and Brian Jensen. Rob brought up that he
was at AVS, the American Vacuum Society meeting, recently, and saw autonomous **ALD** there, something
like the AI-native integrations. He was really impressed with it. Then he watched the recording of the
MRS talk I gave (the recording went up just barely two [days ago]) and saw the generative prototyping and custom design.

**[00:35]** One of the main things he brought up was that commercial systems can't meet the needs of the
in-situ characterization, the automation and the other things he's interested in doing. He's also been
doing more computation, especially now that HPC is more accessible without having to write as much code
or learn Slurm scripts.

**[01:09]** We talked about what the system might do and what it might look like.

**Mechanical testing.** **[01:18]** We talked about mechanical tests. I brought up nanoindentation, and
whether we'd need a custom indenter shape, maybe something like a flat square instead of a standard tip.
We have Vickers hardness, but we could use different indentation profiles to get different properties:
I'm thinking of piercing the forest, if you will, while we're growing it. **[02:13]** Rob brought up
oscillatory measurements, something cyclic. **[02:22]** We talked about three-point bend tests. Rob
suggested that if we grew on a really thin stainless steel foil or something similar, we might be able
to do three-point bend tests and separate out the response due to the carbon nanotubes.

**In-situ characterization.** **[02:50]** For in-situ characterization we talked about optical
measurements; there must be laser-based measurements we can do. I wonder what the interesting in-situ
characterization would be, especially for the questions Rob was raising. He talked about adjusting
ethylene and the other gas ratios, and the thickness of the deposition. I mentioned substrate type.
**[03:32]** Apparently they're really interested in porosity, which is one of the things we could
measure, loosely, by weight: the deposited weight.

**[03:50]** For the mechanical tests, it sounds like testing might be tough on un-infiltrated forests,
but with infiltrated specimens we could get more out of mechanical testing and resolve the response a
bit better.

**The case for the instrument.** **[04:08]** One of the questions Rob brought up, and one I'll probably
want to follow up with him on: what are the interesting scientific questions that need to be answered
and can *only* be answered by this custom piece of equipment that's being proposed? It would also be
good to get a sense of the cost.

**What I'll do.** **[04:36]** I said I would go a bit wild exploring this, following a very similar
protocol and procedure to what I did for the laser powder bed fusion system: what it might look like,
specific parts, a bill of materials, costing, lead times, all of what would be required to build the
system. **[05:06]** It would be nice if somebody else could take on the interactions with vendors:
getting specifications, and getting 3D dimensions and measurements for things as needed.

**Roles and timeline.** **[05:25]** Rob would lead as PI. I'm going to help as much as I can with the
technical work. **[05:38]** It opens, I think, January 4th, and it's due January 29th. So I could also
get the [Claude repo] started there.

**Ordering.** **[05:48]** We talked a little about order automation. We'll probably end up doing some
kind of autofill for the orders, but there will very likely be hundreds of individual pieces, so we'll
want to consolidate (we're doing this anyway) to DigiKey and McMaster-Carr and the like, and minimize the
number of distinct vendors we purchase from.

**People.** **[06:23]** Rob is going to reach out to Don Futaba. I mentioned that Don was the one who
invited me to give that talk last week. **[06:38]** I'm sure there are other folks. [Benji] might be
interested, at least in being aware of it. I think Brian is going to watch the video I showed him the
link to at some point.

**Simulation.** **[06:58]** I had the idea that it would be cool to also run simulations of carbon
nanotube growth. I don't know whether that quite fits molecular dynamics or not, but it's something I'd
like to explore.

**[07:18]** That brings me back to: what are the questions we can answer? That's probably the trickier
part for me to weigh in on, so maybe more conversations with Rob around the scientific questions.
**[07:46]** I want to run a lot of exploration of what simulations we could run, and also make sure the
system design is iterative and can check itself on all sorts of processing and assembly.

**Vendors.** **[08:04]** We'll probably need to do quite a bit of work here. I wonder to what extent
we'll need to go through some of these companies and ask: what do you sell, what could you do, how
much would it cost, what are the capabilities, what's the lead time, and do you have any precedent for
doing this kind of thing?

**AI native.** **[08:32]** Also really lean into the AI-native aspect of it: robotically integrated and
AI native. To me, AI native is more or less: give Claude SSH access over Tailscale and let it run wild,
with some [prods] on our side. I think this could be a really cool showcase and demo of autonomous
prototyping. **[09:08]** We could also get into autonomous assembly for this. We would definitely be
adding a Universal Robots arm to it for this order, frankly a UR10e. **[09:26]** I'd also want a mobile
base for it, so if we could swing putting in a MiR250 with the UR10e, or the UR12e as I guess they call
it now, that would be really good.

**Proposal examples.** **[09:47]** I'm not as familiar with MRIs, so it would be good to ask for some
examples and crowdsource a little. I'm sure Taylor would be happy to send me an example or two of what
he applied for. [Doing] a lot of cringe filtering on the prose.

**[10:12]** Those are some of my ideas, and a summary of the discussion.

---

## Corrections and best guesses

| Time | Heard (Recorder / Whisper) | Written as | Basis |
|---|---|---|---|
| 00:15 | "autonomous ELD" / "autonomous ALD" | autonomous **ALD** (atomic layer deposition) | AVS context; Whisper's reading |
| 00:15 | "AI native Integrations" / "AM native integration" | AI-native integrations | Repeated "AI native" at 08:32 |
| 00:26 | "the Mrs stock" | the MRS talk | Fall 2026 MRS talk |
| 00:30 | "just barely two" | the recording went up barely two [days ago] | Unfinished phrase. The talk itself was "last week" (06:27), so "two" likely refers to the recording |
| 00:30 | "generative prototyping" / "general prototyping" | generative prototyping | Recorder; matches the talk's theme |
| 00:59 | "Using HPC transaction" | HPC is more accessible | Whisper: "using HPC and such" |
| 01:41 | "nano indentation" | nanoindentation | |
| 01:56 | "Vickers" / "vicar's" | Vickers hardness | |
| 02:52 | "in-sature", "Institute" | in-situ | |
| 05:00 | "biller materials" | bill of materials | |
| 05:44 | "the quality record" (both) | [the Claude repo] | Unsure. Sterling starts a Claude-enabled repo for each project, and "it" (the call) opens Jan 4 |
| 05:48 | "auto film" / "autofill" | autofill | Whisper |
| 06:07 | "digikey and McMaster" | DigiKey and McMaster-Carr | |
| 06:23 | "Don futaba" / "Don Fitaba" | Don Futaba | Recorder; a CNT-growth researcher (Don N. Futaba, AIST), not yet confirmed as the same person |
| 06:43 | "Benji" (both) | [Benji] | Not identified |
| 08:50 | "gift Claude SSH access … tail scale" | give Claude SSH access over Tailscale | |
| 09:00 | "some prods" | [prods] | Unsure; possibly "guardrails" |
| 09:23 | "you are 10" / "ur10e" | UR10e (Universal Robots) | |
| 09:35 | "mirror 250" / "amir 250" | MiR250 (Mobile Industrial Robots) | |
| 09:35 | "12v" / "12e" | UR12e | UR's current name for the 12.5 kg UR10e successor |
| 09:47 | "MRAs" / "MRIs" | MRIs | NSF Major Research Instrumentation; Jan 4 / Jan 29 likely BYU's internal limited-submission window, unconfirmed |
| 09:56 | "Cutsource" | crowdsource | |
| 09:59 | "Taylor" | Taylor [Sparks] | Has submitted instrumentation proposals (AURORA PCL); unconfirmed which Taylor |
| 10:04 | "giving a lot of cringe filtering" | [Doing] a lot of cringe filtering | `cringe-filter` prose pass |
