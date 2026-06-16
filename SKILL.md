---
name: management-lecture-review
description: Use when the user wants to turn management-course lecture slides or notes into structured review answers based on learning objectives, with bilingual paragraph answers, English keyword logic chains, and optional insertion into a course review Word document while preserving existing formatting.
---

# Management Lecture Review

Use this skill for management-related courses when the user asks to process a lecture, learning objectives, review questions, or a course review Word document.

## Core Output Goal

Transform each lecture learning objective into a short-answer review question, then answer it from that lecture's relevant content.

Default answer format:

- Left column: complete paragraph answer, with full Chinese answer and full English answer.
- Right column: complete English keyword logic chain corresponding point-by-point to that paragraph.
- One table row per paragraph.
- Use 2-3 paragraphs when natural, but do not force a fixed number.
- In the left column, put the English answer before the Chinese answer.
- Chinese must be fully Chinese. Do not mix English terms into the Chinese answer unless the term is an unavoidable course concept; if used, pair it with Chinese explanation.
- English should use the lecture's wording as much as possible.
- Do not omit information points merely to shorten the answer.

## Default Workflow

1. Identify the lecture source.
   - Use user-specified files first.
   - If no file is specified, search the current course folder for the matching lecture/week PDF, TXT, DOCX, PPTX, or notes file.
   - Prefer extracted TXT if available; otherwise extract from PDF/PPTX/DOCX.

2. Identify learning objectives.
   - Read the lecture's "Learning Objectives", "Learning Outcomes", or equivalent agenda/objective slide.
   - Treat each learning objective as one review question.
   - Preserve the original learning objective wording when forming the question unless the user asks for rewriting.
   - Automatically generate a Chinese translation of each question title.

3. For each learning objective, extract all relevant lecture content.
   - Search the whole lecture, not only nearby slides.
   - Include definitions, frameworks, categories, conditions, examples, strengths, risks, caveats, implementation points, and analytical principles.
   - Do not include slide/page numbers in the final answer unless the user explicitly asks for citations.
   - If multiple objectives overlap, keep the objective-specific answer, but avoid pointless repetition inside a single answer.
   - If the user asks to summarize "by knowledge", merge repeated material into knowledge modules instead of question order, while still noting which objectives it supports.

4. Draft the bilingual answer.
   - Start from the lecture content and keep original wording where possible.
   - Chinese side: natural Chinese, no unnecessary English.
   - English side: concise academic English using lecture terms.
   - Each paragraph should have one clear function, such as definition, classification, comparison, application, or implication.

5. Build the keyword logic chain for each paragraph.
   - Right column must be English only.
   - It must align with the left paragraph point by point.
   - It must be an arrow-based keyword chain, not normal prose.
   - Use `→` as the main connector.
   - Use arrows and relation markers:
     - `→` for sequence or consequence
     - `← because:` for cause
     - `↔ while:` for contrast
     - `therefore:` for conclusion
   - Use `← because:`, `↔ while:`, and `therefore:` only when needed to mark cause, contrast, or conclusion.
   - Do not delete information points from the logic chain.
   - For examples of the expected style, read `references/keyword_logic_chain_examples.md` when needed.

6. Preview before writing unless the user explicitly asks to write directly.
   - Default mode is preview: show one question or one lecture in chat first.
   - Write to Word only when the user says to put/add/write it into the document.

## Word Document Rules

When writing to a course review document:

- Find or create a document named `{course name}复习文档.docx`.
- If the user specifies a target document, use that exact file.
- If no target is specified, search the current course folder and nearby Desktop course folders for an existing matching document before creating a new one.
- Preserve existing highlights, table of contents, headings, styles, and previous content.
- Do not rewrite unrelated sections.
- Add new content under the relevant lecture heading when it exists; otherwise append to the end with a clear lecture heading.
- If the target document already contains content for the same lecture, make a backup first and append by default unless the user asks to replace.
- Use landscape page orientation for these answer tables.
- Use a two-column table:
  - Left column about 45%.
  - Right column about 55%.
  - Adjust column width, font size, and landscape layout to reduce document length.
  - Never shorten by deleting information points.
- Table header:
  - Left: `Bilingual Answer by Paragraph`
  - Right: `English Keyword Logic Chain`
- Each paragraph gets its own row.
- If creating a document from scratch or adding a new table style, prefer the template in `assets/review_table_template.docx` when available.

## Bundled Helpers

- `scripts/extract_lecture_text.py`: extract clean text from TXT, PDF, DOCX, or PPTX lecture files. By default it does not include page or slide markers.
- `scripts/find_learning_objectives.py`: locate likely learning objectives/outcomes from extracted lecture text.
- `scripts/build_review_docx.py`: create or append landscape two-column review tables from structured JSON data.

## Quality Checks

Before finalizing:

- Confirm every learning objective from the lecture has a corresponding question.
- Confirm the answer draws from all relevant lecture content, not only the objective slide.
- Confirm Chinese contains no stray untranslated English except necessary course terms.
- Confirm each paragraph has a matching English keyword logic chain.
- Confirm no information point in the paragraph is missing from the logic chain.
- If modifying Word, verify the document still opens structurally and existing formatting is preserved.

## Do Not Do

- Do not generate mind maps as part of this skill.
- Do not collapse all learning objectives into one answer unless the user asks for knowledge-module summarization.
- Do not remove existing user highlights or formatting.
- Do not use web search for lecture content unless the user asks or the source file is missing and the topic requires verification.
- Do not invent lecture content. If a learning objective is not supported by the provided lecture materials, state the gap and ask whether to use external/general knowledge.
