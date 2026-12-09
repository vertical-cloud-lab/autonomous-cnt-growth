# Debrief: impromptu meeting with Rob Davis and Brian Jensen (2026-12-08)

A voice memo Sterling recorded right after the meeting (Pixel Recorder, 15:56 MT, 10 min 22 s). This is
the **context- and intent-corrected** text, version 2. It reconciles five machine transcripts:

| Key | Source |
|---|---|
| R | Recorder's on-device transcript ([`recorder-transcript.txt`](recorder-transcript.txt); word timings in [`recorder-words.json`](recorder-words.json)) |
| T | Quick faster-whisper `large-v3-turbo` pass ([`whisper-turbo-quick.txt`](whisper-turbo-quick.txt)) |
| A | faster-whisper `large-v3` with a one-sentence context prompt and VAD ([`whisper-large-v3-prompted.txt`](whisper-large-v3-prompted.txt)) |
| B | faster-whisper `large-v3` with no prompt and no VAD ([`whisper-large-v3-noprompt-novad.txt`](whisper-large-v3-noprompt-novad.txt)) |
| C | `large-v3` re-runs of six short stretches, no prompt, no VAD ([`reruns/`](reruns/)) |

The five agree closely ([`window-word-counts.md`](window-word-counts.md)). Where they differ, each
competing reading was also scored with Whisper's own decoder ([`alternatives/`](alternatives/)): the
total log-probability of the reading given the clip ("raw"; higher is better) and the same minus its
score against silence ("PMI"), which removes most of the decoder's bias toward common words but
favors readings with more tokens. Margins below are in nats; a few nats is weak evidence.

Fillers and false starts are removed and sentences are repaired, but nothing is added. Each
`[bracketed]` item is still a guess; the table at the end lists every correction and guess with its
basis. Timestamps point into the audio.

---

**[00:00]** We just got off an impromptu meeting with Rob Davis and Brian Jensen. Rob brought up that he
was at AVS, the American Vacuum Society meeting, recently, looking at autonomous **ALD**, something like
the [AI-native] integration there. He was really impressed with it. Then, just recently, he also watched the
recording of the MRS talk I gave, and saw the generative prototyping and custom design.

**[00:35]** One of the main things he brought up was how commercial systems can't meet the needs of the
in-situ characterization, the automation and the other things he'd be interested in doing. He's also been
doing more computation, especially now that HPC is more accessible without having to write as much code
or learn Slurm scripts.

**[01:09]** We talked about what the system might do and what it might look like.

**Mechanical testing.** **[01:18]** We talked about mechanical tests. **[01:41]** Brian threw out the
idea of nanoindentation. I brought up whether we'd need a custom shape: maybe just a square, or
something different. We've got Vickers hardness, but we could use different indentation profiles to get
different properties. I'm thinking of piercing the forest, if you will, while we're growing it.
**[02:13]** Rob brought up oscillatory measurements, something cyclic. **[02:24]** We talked about
three-point bend tests. Rob brought up that if we grew on a really thin stainless steel foil or something
like that, we might be able to do three-point bend tests and separate out the response due to the carbon
nanotubes.

**In-situ characterization.** **[02:52]** For in-situ characterization we talked about optical; I'm sure
there are some kind of laser-based measurements we can do. I wonder what the interesting in-situ
characterization would look like, especially for the questions Rob was talking about. He talked about
adjusting ethylene and other gas ratios, and the thickness of the deposition. I mentioned substrate type.
**[03:33]** Apparently they're really interested in porosity, which is one of the things we could
measure, loosely, by weight: [deposit] weight.

**[03:45]** For the mechanical tests, it sounds like testing might be tough on un-infiltrated forests,
but with infiltrated specimens we could get a bit more out of the testing and resolve the response a bit
better.

**The case for the instrument.** **[04:08]** One of the questions Rob brought up, and one I'll probably
want to follow up with him on: what are the interesting scientific questions that need to be answered
and can *only* be answered by this custom piece of equipment that's being [proposed]? It would also be
good to get a sense of the cost.

**What I'll do.** **[04:36]** I said I would go a bit wild exploring this, following a very similar
protocol and procedure to what I did for the laser powder bed fusion system: what it might look like,
specific parts, a bill of materials, costing, lead times, all of what would be required to build the
system. **[05:06]** It would be nice if somebody else could take on the interactions with vendors:
getting specifications, and getting 3D dimensions and measurements for things as needed.

**Roles and timeline.** **[05:25]** Rob would lead as PI. I'm going to help as much as I can with the
technical work. **[05:39]** I think it opens January 4th, and it's due January 29th. So I could also get
the Kuali record started there.

**Ordering.** **[05:48]** We talked a little about order automation. We'll probably end up doing some
kind of autofill for the orders, but there will very likely be hundreds of individual pieces ordered, so
we'll want to consolidate (we're doing this anyway) to DigiKey and McMaster-Carr and the like, and
minimize the number of distinct vendors we purchase from.

**People.** **[06:23]** Rob is going to reach out to Don Futaba. I mentioned that Don was the one who
invited me to give that talk last week. **[06:38]** I'm sure there are other folks. Benji [Maruyama]
might be interested, at least in being aware of it. I think Brian is going to watch the video I
[shared] the link to at some point.

**Simulation.** **[06:58]** I had the idea that it would be cool to also run some simulations of carbon
nanotube growth. I don't know whether that quite fits molecular dynamics or not, but it's something I
think would be cool to explore.

**[07:18]** That brings me back to: what are the questions we can answer? That's probably going to be
the trickier part for me to weigh in on, so maybe more conversations [with Rob] around that: the
scientific questions. **[07:46]** I want to run a lot of exploration of what simulations we could run,
and also make sure the system design is iterative and can check itself on all sorts of processing and
assembly.

**Vendors.** **[08:04]** We'll probably need to do quite a bit of work here. I wonder to what extent
we'll need to go through some of these companies and ask: what do you sell, what could you do, how
much would it cost, what are the capabilities, what's the lead time, and do you have any precedent for
doing this kind of thing?

**AI native.** **[08:31]** Also really lean into the AI-native aspect of it: robotically integrated and
AI native. To me, AI native is more or less: give Claude SSH access over Tailscale and let it run wild,
with some [prods] [on our side]. I think this could be a really cool showcase and demo of autonomous
prototyping. **[09:09]** We could also get into autonomous assembly for this. We would definitely be
adding a Universal Robots arm to it for this order, frankly a UR10e. **[09:26]** I also want a mobile
base for it, so if we could swing putting in a MiR250 with the UR10e, or the UR12e as I guess they call
it now, that would be really good.

**Proposal examples.** **[09:47]** I'm not as familiar with MRIs, so it would be good for me to ask for
some examples and crowdsource a little. I'm sure Taylor [Sparks] would be willing to send me an example
or two of things like that. **[10:04]** I'm going to need a lot of cringe filtering on the [prose].

**[10:12]** Those are some of my ideas, and a summary of the discussion.

---

## Corrections and best guesses

"Raw" and "PMI" margins come from [`alternatives/scores.json`](alternatives/scores.json) (cases in
[`alternatives/cases.json`](alternatives/cases.json)); each compares readings of the same clip.

| Time | Heard | Written as | Basis |
|---|---|---|---|
| 00:09 | AVS, American Vacuum Society (all) | AVS | AVS 72 International Symposium, Pittsburgh, Nov 8–13, 2026 ([avs72.avs.org](https://avs72.avs.org/)), so "recently" fits |
| 00:16 | ELD (R); ALD (T, A, B, C) | autonomous **ALD** (atomic layer deposition) | AVS 72 had an AI/ML/autonomous-experimentation topic for thin-film processing ([call for abstracts](https://avs72.avs.org/wp-content/uploads/2026/02/CFA.pdf)) |
| 00:19 | AI native (R); AM native (T, A, B); "the native" (C) | the [AI-native] integration | Bracketed in v2. Raw favors no word at all ("the native integration", +3.2 over "AM", +6.9 over "AI-native"); PMI favors "AI-native" (90.4 vs 88.9 "ML", 87.9 "AM", 84.5 none). Whisper's "AM" may be a filler "um". "AI native" recurs at 08:31 |
| 00:27 | Mrs stock (R); MRS talk (T, A, B) | the MRS talk | MRS Fall Meeting 2026, Boston, Nov 29 – Dec 4 ([mrs.org](https://mrs.org/meetings-events/annual-meetings/archive/meeting/2026-mrs-fall-meeting---exhibit)), "last week" from Dec 8 |
| 00:31 | just barely two (R, T, B); just barely too (A, C) | also … just recently | "Just barely" is Utah usage for "just now" and "too" is "also", so the phrase is complete as said. v1's "two [days ago]" scores 14.0 nats lower (raw) than "too" alone: "days ago" was not said |
| 00:33 | generative (R, B); general (T, A, C) | generative prototyping | Near tie: raw favors "general" by 0.8; PMI favors "generative" by 4.5 |
| 00:59 | HPC transaction (R); HPC and such (T); HPC consumption (A); HPC to (B) | HPC is more accessible | Unchanged from v1 |
| 01:24 | "oops, what was I saying?" (B, C); missing in R, A | dropped | False start. Its window (01:20–01:40) is one of two the word-count check flagged (A's VAD and R missed it); the other is B's "Thank you." at 10:20 |
| 01:41 | throughout (R); riding throughout (T); writing throughout (A, C); Brian threw out (B) | Brian threw out the idea of nanoindentation | **Changed** from v1's "I brought up nanoindentation". "Brian threw out" is the best raw score and beats "Rob threw out" by 10.4 and "I threw out" by 11.6 nats (PMI: 146.9 vs 138.6 and 126.9). "I brought up" follows, for the custom shape **Confirmed by Sterling (Dec 8).** |
| 01:41 | nano indentation | nanoindentation | |
| 01:50 | would we have just sort of a square instead of like what we do different | maybe just a square, or something different | v1's "flat square instead of a standard tip" added "flat" and "standard tip"; removed |
| 01:56 | Vickers (R, B); vicar's (T, A) | Vickers hardness | |
| 02:08 | piercing (R, T, A); you're seeing (B) | piercing the forest | |
| 02:10 | when we're growing it (R, T); overgrowing it (A, B) | while we're growing it | |
| 02:52 | in-sature, Institute (R) | in-situ | |
| 03:35 | porosity (R, T, A); Parensity (B) | porosity | |
| 03:44 | Deposit (R); positive (T, B); composite (A) | [deposit] weight | v1's "deposited weight" scores lowest both ways. Raw: positive −14.4, composite −15.5, deposit −17.3; PMI: deposit 62.7, positive 60.7, composite 59.9. "Composite weight" (weight after infiltration) would also make sense |
| 04:14 | follow up (R, A); fight (T, B) | follow up with him | |
| 04:29 | proposed (R); posed (T, A, B) | being [proposed] | The audio favors "posed" (raw +2.9, PMI +6.0); read as a clipped "proposed", with the same meaning |
| 05:00 | biller materials (R); bill of materials (T, A, B) | bill of materials | |
| 05:39 | opens January 4th … due January 29th (all) | opens January 4th … due January 29th | Matches NSF MRI solicitation [NSF 27-500](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation) (posted Nov 6, 2026): first window Jan 4 – Jan 29, 2027, due 5 p.m. submitter's local time. Organizational submission limits are eliminated, so this is NSF's own window, not a BYU limited-submission round |
| 05:46 | quality record (R, T, A, B, C) | the Kuali record | **Changed** from v1's "[the Claude repo]". All five decodes hear "quality record", including A (with "Claude" in its prompt) and a decode with "Claude repo" or "Kuali Research" as hotwords. "Claude repo" scores last by every measure (raw −32.3 vs "quality record"; PMI 35.5, the lowest). "Kuali" (KWAH-lee) accounts for the sound, and BYU routes proposals through Kuali Research: a selected MRI proposal must be "ready for internal approvals within Kuali Research 10 business days before the institutional deadline" ([BYU Research Development](https://researchdevelopment.byu.edu/limited-submission-opportunities-nsf-major-research-instrumentation)). Raw favors the literal "quality" by 7.5; PMI favors "Kuali" (65.7 vs 57.8), partly because "Kuali" has two more tokens. Needs Sterling's confirmation **Confirmed by Sterling (Dec 8).** |
| 05:49 | auto film (R); autofill (T, A, B) | autofill | |
| 06:09 | digikey and McMaster (all) | DigiKey and McMaster-Carr | |
| 06:23 | Don futaba (R); Don Fitaba (T); Don fataba (A, B) | Don Futaba | Don N. Futaba, AIST (Japan), known for water-assisted "super-growth" CVD of single-wall CNT forests ([Hata, Futaba et al., *Science* 2004](https://doi.org/10.1126/science.1104962)). A search snippet from mrs.org lists him as lead organizer of MRS Fall 2026 symposium MT03, "AI-Driven Workflows and Autonomous Platforms for Functional Material Design and Catalysis", which fits "invited me to give that talk"; mrs.org blocked a direct read, so that part is unconfirmed |
| 06:43 | Benji (all) | Benji [Maruyama] | Most likely Benji Maruyama (Air Force Research Laboratory), whose ARES was the first autonomous research robot, run on CVD carbon nanotube growth ([Nikolaev et al., *npj Comput. Mater.* 2016](https://doi.org/10.1038/npjcompumats.2016.31)). The surname wasn't said |
| 06:51 | showed (R, T); shared (A, B) | [shared] the link | Near tie (shared +0.8 raw, +2.2 PMI). v1's "showed him" scores 11.4 below "shared": no "him" |
| 06:53 | that might be nearing it (all) | dropped | Aside ("that might be about it") |
| 07:34 | with Rob (R); with me (T); with reading (B); with you (C); missing in A | [with Rob] | The scores don't pick out "Rob" (raw favors "with you", PMI "with me"; "Rob" sits mid-pack). Rob is the natural referent for the scientific questions. If it was "with you", Sterling was addressing whoever would process the memo |
| 08:51 | gift Claude SSH access … tail scale (R); gif cloud ssa … overtail scale (A); Cloud SSA … tail scale (B) | give Claude SSH access over Tailscale | |
| 09:00 | Some prods (R); supplements (A); missing in T, B, C | [prods] | Unsure, but the best-supported word: in the same frame "prods" beats "guardrails" (raw +1.8, PMI +6.3), "supervision" (+2.0, +5.1), "prompts" (+3.8, +7.6) and "prompting" (+4.3, +5.3). A's "supplements" is close in sound to "some prods". Read as nudges |
| 09:02 | On our side (R); on the bottom side (A, B) | [on our side] | Bracketed in v2. "on the bottom side" scores 6.5 nats higher (raw) than "on our side", and "on the bot side" 2.1 higher; none of these has a clear meaning |
| 09:24 | you are 10 (R); ur10e (T); UR-10E (A, B) | UR10e (Universal Robots) | |
| 09:35 | mirror 250 (R); amir 250 (T, A, B) | MiR250 (Mobile Industrial Robots) | Current MiR product ([mobile-industrial-robots.com](https://mobile-industrial-robots.com/products/robots/mir250)) |
| 09:35 | 12v (R); 12e (T, A, B) | UR12e | UR's new name for the UR10e, matching its 12.5 kg payload ([universal-robots.com](https://www.universal-robots.com/products/ur12e/)) |
| 09:48 | MRAs (R); MRIs (T, A, B) | MRIs | NSF Major Research Instrumentation |
| 09:56 | Cutsource (R); that's worth (T, A); cross-worth (B) | crowdsource | "crowdsource" beats "outsource" by 4.3 and "that's worth" by 5.9 nats (raw) |
| 09:58 | Taylor (all) | Taylor [Sparks] | Surname not said. Taylor Sparks (Utah) is PI of NSF award [2607535](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2607535), the AURORA PCL test bed (2026); NSF's award search lists no MRI award with him as PI |
| 10:01 | I'm just applied for things like that (R); for things like that (T, A, B, C) | an example or two of things like that | **Changed**: v1's "of what he applied for" is dropped. "He's just applied for things like that" scores 21.8 nats below "… for things like that" |
| 10:05 | giving (R); none (T, A); Going to need (B); I'm going to need (C) | I'm going to need a lot of cringe filtering | **Changed** from v1's "[Doing]". "Going to need" beats "Doing" by 3.3 and "Giving" by 8.2 nats (raw, same frame) |
| 10:09 | On the pros (R); on the intros (B, C) | on the [prose] | The audio favors "intros" (raw +6.1, PMI +3.8); "prose" fits the cringe-filter context ([`sgbaird/cringe-filter`](https://github.com/sgbaird/cringe-filter)) |
| 10:20 | Thank you. (B only) | dropped | Whisper hallucination in trailing silence (no-speech probability 0.87; absent from the re-run of 09:55–10:22) |
