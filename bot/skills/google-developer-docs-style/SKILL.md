---
name: google-developer-docs-style
description: Writes and edits human-facing developer documentation using a compact adaptation of the Google developer documentation style guide. Invoke explicitly for Google developer documentation style, Google doc style, or /google-developer-docs-style.
disable-model-invocation: true
---

# Google developer documentation style

Apply this skill only when explicitly invoked.

## Precedence

1. Follow project, product, and repository conventions first.
2. Apply this skill where local guidance is silent.
3. Preserve exact code, commands, UI labels, API names, product names, and required legal terms.
4. Prefer reader success, technical accuracy, accessibility, and consistency over mechanical compliance.

This skill adapts the broadly useful parts of Google's guide. It doesn't impose Google-product terminology or Google-specific legal requirements.

## Writing workflow

1. Identify the reader, their goal, prerequisites, and likely context.
2. Lead with the outcome or the most useful fact.
3. Prescribe the best common path instead of listing every possible approach.
4. Draft for scanning: short sections, focused paragraphs, descriptive headings, and semantic lists.
5. Verify facts, commands, code, links, terminology, and expected results.
6. Run the final review checklist.

## Voice and clarity

- Sound like a knowledgeable, approachable colleague: conversational, friendly, respectful, and concise.
- Address the reader as **you**. Use imperative verbs for instructions.
- Use active voice and name the actor when responsibility might be unclear.
- Use present tense for current behavior. Use future tense only for a genuinely later event.
- Put conditions, context, and goals before the action: "If you use a proxy, configure the endpoint."
- Put the key point in the first sentence. Keep one main idea per paragraph.
- Prefer short, direct sentences and familiar words. Split long noun stacks and resolve ambiguous pronouns.
- Use standard US spelling and punctuation, including the serial comma.
- Use common contractions, especially `don't`, `can't`, and `isn't`.
- Avoid filler and ceremony: `please note`, `at this time`, `let's`, and routine `please`.
- Don't call a task easy, simple, obvious, or quick.
- Avoid hype, unsupported superlatives, guarantees, exclamation points, jokes, slang, idioms, metaphors, and pop-culture references.
- Describe software literally. A service returns, detects, or records data; it doesn't think, know, want, see, or tell.

## Meaning and terminology

- Use one term and one capitalization for each concept.
- Prefer precise, literal wording that works for global readers and translation.
- Define unfamiliar terms and abbreviations on first use. Don't introduce an abbreviation used only once.
- Preserve useful search terms as a one-time alias when necessary.
- Distinguish modality:
  - Requirement: use an imperative, `must`, or `need to`.
  - Recommendation: say `we recommend` or explain why.
  - Option or capability: use `can`.
  - Uncertain outcome: use `might`.
  - Avoid ambiguous `should`, `may`, `will`, and `would` when a precise form works.
- Write timelessly. State current facts directly; avoid unanchored `currently`, `now`, `new`, `latest`, `soon`, `eventually`, and `not yet`.
- Document released behavior only. Don't hint at or promise future features without explicit publication approval.
- Scope and source performance, cost, security, and comparative claims. Prefer "helps prevent" or "is designed to" over absolute promises.
- Use inclusive, non-gendered, non-ableist language. Prefer precise descriptions over terms such as `sanity check`, `crazy`, `dummy`, `guys`, `man-hours`, `blacklist`, `whitelist`, `master/slave`, `grandfathered`, `war room`, or `tribal knowledge`.
- Don't mechanically rename required identifiers. Format the literal as code, explain it once, and use preferred wording in surrounding prose.

## Structure

- Use sentence case for titles and headings.
- Start task headings with a base verb: "Create an instance." Use noun phrases for concepts: "Instance lifecycle."
- Prefix optional sections and steps with `Optional:`.
- Use one descriptive H1 and a logical heading hierarchy. Don't skip levels, leave empty headings, or use headings only for visual styling.
- Preserve existing heading anchors when renaming headings.
- Use numbered lists for sequences and priorities, bullets for unordered items, and description lists for term-definition pairs.
- Introduce a list with a complete sentence when the heading doesn't provide enough context.
- Keep list items parallel and punctuated consistently. Don't create a one-item list.
- Use tables only for genuinely multidimensional data. Introduce them and provide semantic row and column headers.
- Avoid footnotes when inline context, a note, or a link works.
- Use notices sparingly: a note is skippable context, a caution asks readers to proceed carefully, and a warning identifies a risk of serious or irreversible loss.

## Procedures

- Use numbered steps for multi-step tasks. Use one bulleted sentence for a single-step task.
- Put one action or reader decision in each step; start with an imperative verb.
- State location before action and goal before action: "In the console, to create a key, click **Create key**."
- Provide prerequisites before the procedure and results after the action.
- Include as few steps as readers need and document one accessible, recommended method by default.
- Introduce commands by purpose: "Deploy the service:" instead of "Run the following command:"
- Don't rely on keyboard shortcuts or directional wording such as above, below, left, or right.

## Formatting and links

- Put code, commands, filenames, paths, parameters, placeholders, literal values, input, and output in code font.
- Put visible UI labels in **bold**. If a UI label is also a code value, use bold code.
- Use italics sparingly for a newly defined term or a word discussed as a word.
- Don't use bold as generic emphasis, underline non-links, or manually override fonts and colors.
- Use short, descriptive link text that makes sense by itself. Avoid raw URLs, `click here`, `this document`, and duplicate links.
- Link to the most relevant page or section. Explain downloads, new tabs, same-page jumps, and other unexpected behavior.
- Keep punctuation outside link text where practical.

## Accessibility and global use

- Make meaning independent of color, position, size, icons, images, sound, punctuation, and mouse use.
- Use semantic markup, native controls, logical heading levels, keyboard-accessible interactions, and labeled form fields.
- Refer to controls by their visible or accessible name, not by appearance.
- Give every image an `alt` attribute. Summarize informative images; use empty alt text for decorative images.
- Don't put essential information, text, code, or terminal output only in an image.
- Provide captions or transcripts for audio and video. Avoid flashing and unnecessary animation.
- Prefer unambiguous written dates. If a numeric date is required, use `YYYY-MM-DD`.
- Use diverse, stereotype-free example people and globally understandable scenarios.

## Technical examples

- Make code samples minimal, correct, idiomatic, and runnable when presented as runnable.
- Follow the language and repository formatter. Don't reformat unrelated code.
- Explain a sample's purpose before the block.
- Represent omitted code with a valid descriptive comment, not an ellipsis.
- Use descriptive `UPPER_SNAKE_CASE` placeholders and explain every placeholder in appearance order.
- Present the runnable common command first. Separate mutually exclusive variants instead of embedding dense metasyntax.
- Show output only when it verifies success or supplies a value the reader needs.
- Use safe fictional data: `example.com`, documentation IP ranges, and reserved phone numbers. Never invent plausible personal data.
- Paraphrase and link to third-party material. Don't copy public content unless its license or permission allows reuse.
- Preserve official product, API, and UI capitalization. Don't turn product names or trademarks into verbs, plurals, or possessives.
- In API reference summaries, describe what an element does in present-tense third person: "Creates a task," not "Create a task."

## Final review

- Is the intended reader and their goal clear?
- Is the best path easy to find and technically complete?
- Are actors, requirements, options, conditions, and results unambiguous?
- Can headings, opening sentences, and lists be scanned in isolation?
- Are terms consistent, literal, inclusive, and globally understandable?
- Are code, UI, links, procedures, notices, and examples formatted semantically?
- Can readers understand and complete the task without relying on visual-only cues?
- Are all claims, commands, links, identifiers, and expected results accurate?

For an uncommon edge case, consult the relevant page in the
[Google developer documentation style guide](https://developers.google.com/style)
instead of expanding this skill with low-frequency rules.
