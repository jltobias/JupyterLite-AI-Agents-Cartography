# Map author interview

The **Orchestrator-Cartography-Agent** conducts this interview before the specialists draft a map. It can also use the questions when an author brings an existing figure for revision. Ask one question at a time in the author’s vocabulary. Carry forward answers already in the manuscript, data files, or conversation. Use the follow-ups only where a decision is still open. If the author delegates a choice, record the agent’s proposal and its reason so the author can review it on the first proof.

## 1. Purpose

**What question should this map help a reader answer?**

Which comparison, decision, or discovery matters? Draft a title naming the subject, place, and observation period. Would a reader picking up the map alone understand what was measured? For a manuscript, ask which passage the figure supports. For an exploratory map, ask what the reader should be able to investigate. For a revision, ask the author to point to the part of the current figure that prompted the request.

**What could a scientist learn or do with this figure that is difficult with the results table alone?** Ask for the claim or comparison in a sentence. Which observation supports it, and what uncertainty could change it? Use that answer to decide what the agents should make visible.

## 2. Empathy with end-users

**Picture one person using the map. Where are they, what do they already know, and what are they trying to do?**

Ask what may make that task difficult at the actual viewing size, in the reader’s language, or with their way of accessing the figure. What should someone using a screen reader learn from the alt text? Which terms, place names, or boundaries would the people represented recognize? Has anyone from that audience described a point of confusion? If the audience includes both specialists and the public, ask whose task takes priority when the design needs a trade-off.

**Whose experience could change how we draw this map?** For the watershed figure, invite a water scientist, a scientist in a neighboring field, a field volunteer who uses the results, and a resident encountering the study for the first time. Ask each what they would use the figure for. Record which people the team has heard from directly and whose needs the agents are still guessing about.

**Where do readers’ experiences differ most for this task?** Choose something concrete, such as how often someone reads sampling maps. Who could try the proof who has never read one, reads one every field day, or uses one occasionally? What might we miss by hearing from only one part of that range? [Design teams and review perspectives](DevelopmentPlan.md#design-teams-and-review-perspectives)

## 3. Map layers

**Which layers supply the evidence for the reader’s task, and which help them locate or interpret it?**

Inventory the supplied files first. For each layer, confirm its role, the place and dates it represents, and the field or feature to show. For a rate or percentage, ask what counts in the numerator and denominator. For estimates, ask how to recognize missing, uncertain, or withheld values. Confirm any join, geographic mismatch, or difference in dates that could change the interpretation. Record which layers are needed and which may be omitted at a smaller scale.

## 4. Visual hierarchy

**When a reader first glances at the map, what should catch their eye? Where should they look next?**

Ask the author to rank the focal pattern, supporting evidence, and geographic context. Which boundaries, basemap features, or overlays could compete for attention? What should stay visible even when it is secondary, such as an uncertainty symbol? Use the ranking to guide contrast, opacity, symbol weight, and drawing order.

## 5. Typography hierarchy

**Which kinds of text should readers be able to tell apart, and which words deserve the most emphasis?**

Walk through the title, feature names, annotations, legend, and source line. Ask where size, weight, or italic type should convey a difference in meaning. Confirm required fonts, languages, scripts, diacritics, and publisher limits. If the author has no type preference, offer a specimen at the intended reading size with real names from the map.

## 6. Feature annotations

**Where would a short explanation help the reader understand what happened or why a feature matters?**

Ask the author to point to the feature, area, or event, give the proposed wording in plain language, and identify the evidence behind it. Where should the essential note appear on the map or in its attached caption so it survives a static export? What extra detail would be useful on interaction? For example, a callout might say “Only three valid samples were collected here, so no percentage is shown.” Record what the note refers to and any qualification it must retain.

## 7. Feature labels

**Which features must readers be able to name or find?**

A label such as *North Fork* identifies a feature. Confirm the field or naming authority, exact spelling, preferred language, and any accepted abbreviation. Ask which names must survive at the smallest size and which can yield space. If two required names compete, are a leader line, an inset, or a shortened name acceptable? Keep each label tied to its feature ID so the author can correct it later.

At a fork in a river or road, which branch should a reader be able to trace? Ask the author to point it out on the unlabeled map. Use that answer to compare a name following the bend with a straight label and leader at publication size. [Curved label test](DevelopmentPlan.md#curved-typography-and-line-labels)

## 8. Design and publication constraints

**Where will the finished map appear, and what must work in that format?**

If the author is working in RustGIS, ask which open map and layers supply the evidence. What should the author be able to edit afterward in the map and on the layout page? Record the intended map and layout names so a later chat request can target the right figure.

Confirm the journal column width or screen size, page orientation, export format, and color or grayscale requirements. Which named region will help an unfamiliar reader locate the study area in the locator inset? Which distance and units would be useful on the scale bar? The agents can propose a projection and north indicator for that view. Confirm the legend wording, measurement units, class boundaries, and symbols for special data states. For a series, which decisions must be consistent across panels? If two designs remain plausible, ask which reader task the agents should use to compare their proofs.

**Which familiar design choice would you invite the agents to challenge?** For example, readers may expect uncertainty in the legend, while an agent may propose mapping it in a second panel. What evidence and caveats must both designs preserve? What result from trying them with readers would persuade you to adopt the alternative?

When opening up the choices, ask each design team, “What possibility has the other team overlooked?” When narrowing them down, ask, “Which difference matters most to readers, and what task would let us see it?” Keep any unresolved objection with the chosen proof and ask what observation would lead the teams to reopen the choice.

## 9. Effectiveness and quality

**What should a representative reader be able to do with the finished figure, and what would count as success?**

Agree on a task, an expected answer, the intended medium, and a sign that revision is needed. Give the reader the exported map alone. For example, “Where and when were these samples taken? Point to a catchment with a measured zero and one with no valid samples. Explain the difference using the legend. Where would you find the source?” Ask who could try this and which errors would matter most. Separately, ask what source value, unit, boundary, or class assignment the agents can check independently for scientific accuracy.

**What could someone read correctly on the map and still misunderstand?** Record one plausible wrong conclusion and what evidence would help the reader correct it. If the author has an earlier or simpler map, use it as a comparison for the same reader task. Carry the expected answer and likely confusion into the [map evaluation rubric](DevelopmentPlan.md#map-evaluation-rubric).

**Would you like the agents to compare two designs or invite an independent AI review?** Which scientific choice should they investigate? For example, would a different set of class breaks change which catchments appear exceptional? Agree on the source comparison that could settle the question and which proof, data, or code the author may share with each reviewer. [Optional AI review panel](DevelopmentPlan.md#optional-ai-review-panel)

## 10. Metadata, provenance, and credits

**What should another scientist know to cite this map, understand its limits, and reproduce it?**

Read back each layer’s creator, source title, observation dates, source release or version, license, and required attribution. Ask who should appear in the map byline and how to cite the map and its data. Show the proposed on-map credit strip to the author. It includes those credits, citations, the data period, projection and a separately labeled map creation or revision timestamp with time zone. Confirm which plotted values may be shared and which materials need aggregation. Record field definitions, transformations, uncertainty, full citations and model or manual edits in the downloadable metadata.

## 11. Long-term resonance

**Imagine a reader describing this map to a colleague a week later. What one sentence do you hope they say, and what qualification should they remember with it?**

What similar-sounding conclusion would overstate the evidence? For an exploratory map, the lasting message may be a question worth pursuing. If delayed feedback is feasible, agree on an interval and ask a reader later, without showing the map, “What do you remember about the pattern, and what could you conclude from it?” Compare the reply with the author’s intended meaning and caveat. Without a follow-up, record the takeaway as a design goal.

## Read back the brief

Close in the author’s own terms. “You want **[reader]** to use this map to **[task]**. The evidence comes from **[layers]**. At **[final size or medium]**, they should notice **[first priority]** and understand **[qualification]**. We’ll check that by **[reader task and success criterion]**. Which part would you change?”

Carry the author’s corrections into the [agent contracts](DevelopmentPlan.md#contracts-and-revision). Mark open questions, delegated choices, and author decisions so the next specialist knows which is which.

| Project record | Interview answers to carry forward |
| --- | --- |
| `MapBrief` | Purpose, reader and setting, intended scientific use, claim or comparison, geographic and temporal scope, publication constraints, lasting takeaway and caveat. |
| `LayerManifest` | Layer roles, sources, versions, rights, units, coordinate systems, joins, data limitations, and sharing restrictions. |
| `MapSpec` | Title, visual and type priorities, labels, annotations, class breaks, symbols, legend, projection, scale bar, orientation, locator inset, layout, caption and visible credits. Verify these against the [standalone map standard](DevelopmentPlan.md#standalone-map-standard). |
| `RunPlan` and run manifest | Planned preparation, rendering, and verification steps. Capture actual operations, versions, and edits when the map is made. |
| `ReviewReport` | Agreed scientific checks, reader tasks, and success criteria. Tie reader observations, optional AI findings, requested revisions, author decisions, and retest results to the proof each concerns. |

## Reader feedback on a prototype

Invite someone who would use the figure to try the agreed task with the exported proof at its intended size. Save the prototype ID and the reader’s first answer before offering help. Then ask one question at a time.

- “What on the map led you to that answer? Point to the feature, label, or legend entry you used.”
- “Where did you hesitate? What change would help you use this figure in your work?”
- On the revised proof, give the reader the same task before revealing the edit. “What, if anything, was easier or harder this time?”

Keep the reader’s words alongside their suggested improvement. Record which suggestion the author chose, which specialist revised the map, and whether the new proof met the original success criterion. Ask a fresh reader to try the revised map when prior exposure could explain an improvement. [Human-centered design cycle](DevelopmentPlan.md#human-centered-design-cycle)

Collect each reader’s first interpretation before a group discussion. If one resident reads the hatch as a warning while every other reader reads it as sparse sampling, keep their exact interpretation with the feature they pointed to. Invite them to try the revised legend and record what they understand this time.

### When someone reports a problem

Invite corrections during testing and after release. Start with the reporter’s account, even when it challenges the whole figure. “Which version did you see? What did it lead you to conclude, and where does that conclusion break down?” If they raised it before, ask what the last revision left unresolved. “What would you need to see or be able to do to consider this corrected?”

Read the concern back to check that the agents understood it. If it calls the brief into question, return to the author and intended readers. “What scientific question does the figure need to answer now? What evidence could support it?” The orchestrator can start again from the revised brief and bring the new proof back to the reporter for the agreed check. [Correction and remediation](DevelopmentPlan.md#correction-and-remediation)
