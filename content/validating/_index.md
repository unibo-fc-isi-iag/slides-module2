+++

title = "[IAg] Validating Generative Software"
description = "How to evaluate LLM-based software: test datasets, deterministic scorers, LLM-as-a-Judge, with DeepEval and MLflow"
outputs = ["Reveal"]

+++

# Validating Generative Software

{{% import path="reusable/footer.md" %}}

---

## Outline

1. [The general concept](#/validation): why LLM-based software is hard to test, and what an _evaluation_ is made of: [test dataset](#/test-dataset), [system under test](#/system-under-test), scorers ([deterministic](#/scorers-deterministic), [statistical](#/scorers-statistical), [LLM-as-a-Judge](#/llm-as-a-judge) and [G-Eval](#/g-eval), [humans](#/scorers-humans)), [measuring agreement](#/cohens-kappa)
2. [How much evidence](#/evidence) is needed, and the [technological landscape](#/eval-frameworks) of evaluation frameworks
3. Examples: testing the letter-scoring system with [DeepEval](#/test-deepeval) and [MLflow](#/evaluate-mlflow)
4. Exercises on the running example: [complete the test suite of the letter-scoring system](#/exercise-all-fields), [testing infrastructure for ID documents extraction](#/exercise-id-tests)

> Recall: we assume the reader is familiar with [structured outputs](../prompting/#/structured-output) and with the [running example](../#/running-example), from the previous lecture

---

{{% section %}}

{{< slide id="validation" >}}

## Validating generative software: the general concept

- LLM-based software is hard to test:
    + outputs are _non-deterministic_ (same input, different outputs)
    + outputs are _open-ended_ (many correct answers, no single expected value)
    + behaviour changes whenever the _prompt_, the _model_, or the _provider_ changes, even silently
- Hence, rather than _only_ unit tests (pass/fail on one run), we need __evaluations__ (a.k.a. _evals_): measuring _how often_, and _how well_, the system behaves as expected, on a _dataset_ of representative inputs
    + evaluations can still _run on_ unit-test frameworks (e.g. `pytest`), if assertions are on _rates_ or _thresholds_, rather than on single exact outputs

- Ingredients of an evaluation:
    1. a [__test dataset__](#/test-dataset): _known_ inputs, each with the _expected_ results (a.k.a. _expectations_), designed by _humans_ __before__ testing
    2. the [__system under test__](#/system-under-test): prompt + model + code, within _chosen_ boundaries
    3. __scorers__ (a.k.a. _metrics_), mapping each (input, output, expectation) to a _score_ or a _pass/fail_, by means of:
        * [__deterministic__](#/scorers-deterministic) code
        * [__statistical__](#/scorers-statistical) similarity to a reference text
        * [__LLM-as-a-Judge__](#/llm-as-a-judge): another LLM grades the output, according to a natural language _rubric_
        * [__humans__](#/scorers-humans)
    4. an __aggregation__ (e.g. pass rate, mean score), to be compared across _versions_ of the system (_regression testing_)

---

{{< slide id="test-dataset" >}}

## Ingredient 1: the test dataset, and the expected results

{{< image src="./test-dataset.svg" max-h="42vh" alt="A test dataset as a table, written by domain experts before testing: one row per test case (typical, edge case, adversarial, regression), with an input letter and its expected results; each expectation is tagged with the kind of check it is meant for (exact, range, reference text, property); the table is saved as a YAML data file, versioned with the code" >}}

{{% small "90%" %}}
{{% multicol %}}
{{% col class="col-6" %}}
- Written by _humans_ who know the domain, __before__ looking at the outputs (otherwise, one ends up _accepting_ whatever the system does)
- __Cover__ the input space, not just the happy path:
    + _typical_ cases, _edge_ cases (shallow, ambiguous, incomplete inputs)
    + _adversarial_ cases (e.g. [prompt injections](../agents/#/security) hidden in the input)
    + _regressions_: every bug found becomes a new test case
{{% /col %}}
{{% col class="col-6" %}}
- Each expectation is meant for a _kind_ of check: __exact__ values, __ranges__, __reference__ texts, or just __properties__ (no expected value)
- Kept as a _data file_ (YAML, JSON, CSV), _versioned_ with the code
- Keep test cases __out of the prompt__ (e.g. as few-shot examples): the system would just _memorise_ them
- Start small (tens of cases), then grow: but small datasets give [weak evidence](#/evidence)
{{% /col %}}
{{% /multicol %}}
{{% /small %}}

---

{{< slide id="system-under-test" >}}

## Ingredient 2: the system under test, and its boundaries

{{< image src="./system-under-test.svg" max-h="36vh" alt="Three nested, dashed boundaries around an LLM-based pipeline (test input, pre-processing, prompt template plus model, post-processing, output): the innermost is a single LLM call, the middle one the component including pre- and post-processing code, the outer one the end-to-end application including retrieval, tool calls, other agents, UI and databases; smaller boundaries are fast, cheap and make failures easy to locate, larger ones are realistic but slow and costly" >}}

{{% small "90%" %}}
{{% multicol %}}
{{% col class="col-6" %}}
- The _system under test_ (SUT) is whatever turns a test _input_ into an _output_ to be scored: choosing its __boundary__ is choosing _what_ is tested
    + _single LLM call_: is the prompt good, for this model?
    + _component_: does the code around the call do its job?
    + _end-to-end_: does the whole application work? (cf. evaluating [RAG](../rag/) and [agents](../agents/))
- Usually, _several_ boundaries are tested (cf. _unit_ vs. _integration_ tests)
{{% /col %}}
{{% col class="col-6" %}}
- __Import__ the SUT _as is_: tests must not re-implement it
- What is _outside_ the boundary should be _fixed_ (e.g. a frozen document collection, stubbed tools), to make runs comparable
- A __version__ of the SUT = prompt + _pinned_ model (a _snapshot_, not an alias like `latest`) + parameters (e.g. temperature) + code
    + record it along with each result; change _one_ thing at a time
- Agents can also be scored on their _trajectories_ (e.g. which tools were called), not only on final outputs
{{% /col %}}
{{% /multicol %}}
{{% /small %}}

---

{{< slide id="scorers-deterministic" >}}

## Ingredient 3: scorers (pt. 1) — deterministic scorers

{{< image src="./scorer-deterministic.svg" max-h="42vh" alt="A deterministic scorer is code: given an output and its expectations, it checks schema validity, exact match of normalised names, score within the expected range, e-mail format via a regular expression, and an invariant (issue date before expiry date), yielding pass/fail or the number of checks passed; relational checks compare outputs across test cases, e.g. Rossi's score must be higher than Ali's" >}}

{{% small "90%" %}}
{{% multicol %}}
{{% col class="col-6" %}}
- __Code__ that maps (input, output, expectation) to pass/fail, or to a number
    + _schema validity_ (e.g. parsing the output with Pydantic)
    + _exact match_ (names, IDs, dates), possibly after _normalisation_ (case, blanks, word order)
    + _tolerant match_: _ranges_, numeric tolerance, set inclusion
    + _format_: regular expressions (e-mails, codes)
    + _invariants_: hold whatever the expected values (e.g. issue date < expiry date; quoted sentences occur in the input)
{{% /col %}}
{{% col class="col-6" %}}
- __Relational__ (a.k.a. _metamorphic_) checks hold _across_ test cases, or across runs:
    + "the strongest letter gets the highest score"; "a paraphrased letter gets the same score"; "$N$ runs agree on the name"
    + robust to the variability of _single_ outputs
- Fast, free, reproducible, explainable: but only for what can be _specified_ in code
- [Structured outputs](../prompting/#/structured-output) make _most_ fields checkable with code
- Rule of thumb: check with code __everything__ code can check
{{% /col %}}
{{% /multicol %}}
{{% /small %}}

---

{{< slide id="scorers-statistical" >}}

## Ingredient 3: scorers (pt. 2) — statistical scorers

{{< image src="./scorer-statistical.svg" max-h="42vh" alt="A statistical scorer compares an output text with a reference text: word (n-gram) overlap metrics such as BLEU, ROUGE or edit distance give 0.41, embedding similarity (cosine of the angle between two meaning vectors) gives 0.89; the score is compared with a threshold to decide pass/fail; pitfall: 'the applicant has weaknesses' and 'the applicant has no weaknesses' are very similar for both metrics, yet opposite in meaning" >}}

{{% small "90%" %}}
{{% multicol %}}
{{% col class="col-6" %}}
- A _formula_ measuring the __similarity__ between the output and a _reference_ text, in $[0, 1]$, then compared with a _threshold_
    + _word overlap_: [BLEU](https://aclanthology.org/P02-1040/) (precision of n-grams, born for translation), [ROUGE](https://aclanthology.org/W04-1013/) (recall of n-grams, born for summarisation), edit distance (short strings)
    + _embedding similarity_: cosine of the [embeddings](../rag/#/embeddings) of the two texts, [BERTScore](https://arxiv.org/abs/1904.09675) (token by token)
{{% /col %}}
{{% col class="col-6" %}}
- Cheap, reproducible, no LLM needed (except an _embedding_ model)
- But:
    + a _reference_ text is needed for each case
    + they measure _surface_ similarity, not correctness: negations, numbers, names may flip the meaning at almost no cost
    + they correlate poorly with human judgement on open-ended outputs (cf. [G-Eval](https://arxiv.org/abs/2303.16634)), and thresholds are arbitrary (calibrate them on human labels)
- Useful as cheap _regression signals_ ("did the output drift?"); not used in the examples of this lecture
{{% /col %}}
{{% /multicol %}}
{{% /small %}}

---

{{< slide id="llm-as-a-judge" >}}

## Ingredient 3: scorers (pt. 3) — LLM-as-a-Judge

{{< image src="./scorer-llm-judge.svg" max-h="38vh" alt="LLM-as-a-Judge: a rubric (is every strength backed by a sentence of the letter? score 0-1, reasoning first), the input letter, the output, and an optional reference are given to a judge LLM (another model, low temperature), which returns a structured output with reasoning and score; the score is compared with a threshold, and the reasoning becomes the failure message; before trusting it, the judge is validated by comparing its grades with human grades on a small sample (accuracy, Cohen's kappa)" >}}

{{% small "90%" %}}
{{% multicol %}}
{{% col class="col-6" %}}
- Idea: use a (strong) LLM to _grade_ outputs, according to some _criteria_ (cf. [Zheng et al. (2023)](https://arxiv.org/abs/2306.05685), and the survey by [Gu et al. (2024)](https://arxiv.org/abs/2411.15594))
    + _pointwise_ (grade one output on a scale), or _pairwise_ (which of two outputs is better?), with or without a _reference_ answer
    + the judge's prompt is a _rubric_, and its answer is (ideally) a __structured output__: score + rationale
    + asking for the _rationale first_ helps (cf. [chain-of-thought](../prompting/#/letter-tone)); [G-Eval](#/g-eval) goes further, by first generating _evaluation steps_ from the criteria
{{% /col %}}
{{% col class="col-6" %}}
- Known __biases__ of judges:
    + _position_ bias (preferring the first, or the second, option in pairwise comparisons), cf. [Wang et al. (2023)](https://arxiv.org/abs/2305.17926)
    + _verbosity_ bias (preferring longer answers), and _self-preference_ (preferring outputs of the _same_ model family)
- Good practices:
    + use a _different_ (and possibly stronger) model as judge, with _low_ temperature
    + prefer _narrow_, _binary_ criteria (e.g. "is every strength supported by the letter?") over vague ones (e.g. "is it good?")
    + __validate the judge__: compare its grades with _human_ grades, on a small sample, before trusting it
        * measure _agreement_: raw accuracy, plus [Cohen's κ](#/cohens-kappa), which discounts _chance_ agreement (cf. [Thakur et al., 2024](https://arxiv.org/abs/2406.12624))
    + use judges only for what _cannot_ be checked with code
{{% /col %}}
{{% /multicol %}}
{{% /small %}}

---

{{< slide id="g-eval" >}}

## Ingredient 3: scorers (pt. 4) — LLM-as-a-Judge, by example: G-Eval

{{< image src="./g-eval.svg" max-h="42vh" alt="G-Eval in three steps: 1) once per metric, the judge LLM turns the criteria written by the developer (the output describes the author-applicant relationship consistently with the expected one; penalise contradictions, omissions, invented facts) into numbered evaluation steps; 2) for each test case, the judge receives the evaluation steps, the actual output and the expected output, and answers with a score from 0 to 10 and a reason; 3) the probabilities of each score token (0.05 for 6, 0.20 for 7, 0.55 for 8, 0.15 for 9, 0.05 for 10) are used to compute the weighted score 7.95, normalised to 0.80, which passes the 0.7 threshold; without token probabilities, the plain score 8/10 is used" >}}

{{% small "90%" %}}
{{% multicol %}}
{{% col class="col-6" %}}
- [G-Eval](https://arxiv.org/abs/2303.16634) (Liu et al., 2023) is a _recipe_ for LLM judges, implemented by DeepEval's `GEval` metric (used in [Example 1](#/test-deepeval)):
    1. you write the _criteria_, in natural language; the judge expands them into _evaluation steps_ (a chain of thought), __once__ per metric
    2. for each test case, the judge reads the steps and the _selected_ fields of the case (`evaluation_params`), and answers with a _score_ (0–10 in DeepEval) and a _reason_
    3. the final score is the __average__ of the possible scores, _weighted_ by the probability the judge gives to each of them, normalised to $[0, 1]$
{{% /col %}}
{{% col class="col-6" %}}
- Why weighting? A single integer is coarse (many ties); the weighted average is _finer-grained_ and tells how _sure_ the judge is
    + it needs the _log-probabilities_ of tokens (`logprobs`), which not all providers expose: otherwise the plain score is used
- Generated steps may _vary_ across runs: for reproducibility, write them yourself (`evaluation_steps=[...]` instead of `criteria=...`)
- The _reason_ comes for free: it is the failure message of the test
{{% /col %}}
{{% /multicol %}}
{{% /small %}}

---

{{< slide id="scorers-humans" >}}

## Ingredient 3: scorers (pt. 5) — humans

{{< image src="./scorer-humans.svg" max-h="38vh" alt="Human scorers: a sample of outputs and annotation guidelines (criteria, scale, examples) are given to three annotators, A, B and C, who label each output pass or fail; the majority label is taken, and agreement among annotators is measured with Fleiss' kappa, low agreement meaning an ill-defined criterion; the resulting human labels, the gold standard, are used to score what nothing else can, to validate LLM judges and calibrate thresholds, and to become expectations of the test dataset" >}}

{{% small "90%" %}}
{{% multicol %}}
{{% col class="col-6" %}}
- People grade a _sample_ of outputs, following written __guidelines__ (criteria, scale, examples: the same _rubric_ a judge would get)
    + _domain experts_ (e.g. the committee), _crowd_ annotators, or _users_ (thumbs up/down, edits, acceptance rate, in production)
    + _pointwise_ grades, or _pairwise_ preferences (e.g. [Chatbot Arena](https://arxiv.org/abs/2403.04132))
- Several annotators per output: measure their _agreement_ ([Cohen's κ](#/cohens-kappa) for 2, [Fleiss' κ](https://en.wikipedia.org/wiki/Fleiss%27_kappa) for more)
    + low agreement means the _criterion_ is ill-defined, rather than that the system is bad
{{% /col %}}
{{% col class="col-6" %}}
- The most _reliable_ for subjective or domain-specific qualities, and the _reference_ for all other scorers
- But slow, costly, and not repeatable at each commit: hence used __sparingly__, to:
    + write the _expectations_ of the test dataset
    + _validate_ LLM judges, and _calibrate_ thresholds
    + _spot-check_ the system in production
- Humans are biased too: fatigue, anchoring, and _automation bias_ (trusting whatever the AI says)
{{% /col %}}
{{% /multicol %}}
{{% /small %}}

---

{{< slide id="cohens-kappa" >}}

## Measuring agreement among scorers: Cohen's κ

{{< image src="./cohens-kappa.svg" max-h="36vh" alt="Cohen's kappa in three steps: 1) a contingency table of 20 outputs graded by a human and by a judge: both pass 14, both fail 2, disagreements 2 and 2, each rater passing 16 out of 20; 2) observed agreement p_o = 0.80, chance agreement p_e = 0.8 times 0.8 plus 0.2 times 0.2 = 0.68, shown as a bar where 0.68 is due to chance, 0.12 is agreement beyond chance, out of a room beyond chance of 0.32; kappa = 0.12 / 0.32, about 0.38; 3) kappa 1 means perfect agreement, 0 no better than chance, below 0 worse than chance; a judge always saying pass also has p_o = 0.80, but p_e = 0.80, hence kappa = 0; on the conventional Landis and Koch scale (slight, fair, moderate, substantial, almost perfect), our judge's 0.38 is fair" >}}

{{% small "90%" %}}
{{% multicol %}}
{{% col class="col-6" %}}
- Two scorers $A$ and $B$ (a judge and a human, or two humans) label the _same_ $N$ outputs, with labels $\ell \in L$ (e.g. $L = \lbrace \text{pass}, \text{fail} \rbrace$): how much do they __agree__?
- _Observed_ agreement: $p_o = \frac{1}{N} \sum_{i=1}^{N} [a_i = b_i]$, i.e. the share of outputs with the _same_ label (diagonal of the table, over $N$)
- _Chance_ agreement: $p_e = \sum_{\ell \in L} p_A(\ell) \cdot p_B(\ell)$, i.e. how often $A$ and $B$ would agree by labelling _independently_, each at their own rates
    + $p_A(\ell)$ = share of outputs that $A$ labels $\ell$ (row total, over $N$); $p_B(\ell)$ likewise (column total, over $N$)
{{% /col %}}
{{% col class="col-6" %}}
- [Cohen's κ](https://en.wikipedia.org/wiki/Cohen%27s_kappa) ([Cohen, 1960](https://doi.org/10.1177/001316446002000104)): $\kappa = (p_o - p_e)/(1 - p_e)$, the share of the _room beyond chance_ actually achieved
    + $1$ = perfect, $0$ = chance, $< 0$ = systematic disagreement
    + the bands of [Landis & Koch (1977)](https://doi.org/10.2307/2529310) are a _convention_, not a law
- Why not just $p_o$? It is misleading when one label is much more frequent: a judge always saying "pass" agrees on every output that _should_ pass
- Variants: [Fleiss' κ](https://en.wikipedia.org/wiki/Fleiss%27_kappa) (more than 2 scorers), _weighted_ κ (_ordinal_ scales, e.g. 1–5: near-misses count less), _correlation_ (e.g. Spearman's, for continuous scores)
- On a small sample, κ is itself an _estimate_, with [wide uncertainty](#/evidence)
{{% /col %}}
{{% /multicol %}}
{{% /small %}}

---

## Validating generative software: an intuitive example

{{< image src="./evaluation-pipeline.svg" max-h="65vh" alt="An evaluation pipeline: a test dataset of three letters with expectations goes through the system under test (prompt template, model, and the LetterInfo Pydantic model defining the output schema); outputs are checked by deterministic, relational and LLM-as-a-judge scorers, and the pass/fail report feeds back into the system under test" >}}

---

{{< slide id="evidence" >}}

## How much evidence?

- A pass rate is an _estimate_, and small datasets give __wide__ uncertainty:
    + e.g. 3 letters out of 3 passing $\Rightarrow$ the 95% [Wilson](https://en.wikipedia.org/wiki/Binomial_proportion_confidence_interval#Wilson_score_interval) confidence interval of the true pass rate is $[0.44, 1]$
    + hence, report pass rates _with_ confidence intervals (cf. [Miller, 2024, "Adding Error Bars to Evals"](https://arxiv.org/abs/2411.00640))
- Outputs are _non-deterministic_: repeat $N$ runs per test case, and look at the _distribution_, not at a single run
- Comparing two versions (prompts, models) _fairly_:
    + same test cases, same number of runs, _one_ factor changed at a time
    + compare them _paired_, case by case (e.g. [McNemar's test](https://en.wikipedia.org/wiki/McNemar%27s_test) on pass/fail, or paired differences of scores), rather than comparing two averages

---

{{< slide id="eval-frameworks" >}}

## Evaluation frameworks: the technological landscape

| Tool | Style | Scorers / judges | Results in | Docs |
|---|---|---|---|---|
| [DeepEval](https://github.com/confident-ai/deepeval) | _unit-test_ like, on top of `pytest` | many built-in metrics (G-Eval, hallucination, RAG, agents), custom ones | terminal; optional cloud dashboard | [link](https://deepeval.com/docs/getting-started) |
| [MLflow](https://mlflow.org/) GenAI | _experiment_ tracking: runs, datasets, traces | code scorers (`@scorer`), built-in and custom judges (`make_judge`) | local (or remote) tracking server, with web UI | [link](https://mlflow.org/docs/latest/genai/eval-monitor/) |
| [promptfoo](https://www.promptfoo.dev/) | _declarative_ (YAML), CLI, language-agnostic | assertions, model-graded rubrics, red-teaming | terminal, local web UI | [link](https://www.promptfoo.dev/docs/intro/) |
| [OpenAI Evals](https://github.com/openai/evals) | registry of evals + platform | templates, model-graded | OpenAI dashboard | [link](https://developers.openai.com/api/docs/guides/evals) |
| [Ragas](https://docs.ragas.io/) | library of metrics | focused on _RAG_ and agents | Python objects, dataframes | [link](https://docs.ragas.io/) |
| [Inspect](https://inspect.aisi.org.uk/) | framework for _benchmarks_ and safety evals | solvers + scorers, model-graded | log viewer | [link](https://inspect.aisi.org.uk/) |
| [LangSmith](https://www.langchain.com/langsmith) | tracing + evals, by LangChain | code and LLM evaluators | cloud dashboard | [link](https://docs.langchain.com/langsmith/evaluation) |

- __Same metamodel__ everywhere: _dataset_ $\times$ _system under test_ $\rightarrow$ _outputs_ $\rightarrow$ _scorers_ $\rightarrow$ _report_
- __Differences__: _how_ datasets and scorers are declared (code vs. configuration), _where_ results go (terminal, local UI, cloud), and _batteries included_ (built-in metrics)

{{% /section %}}

---

{{% section %}}

{{< slide class="print-compact" id="test-deepeval" >}}

## Example 1: Testing the Letter Scoring System with DeepEval (pt. 1)

{{% small "85%" %}}

> __Goal__: set up a _test suite_ for the [LangChain letter-scoring system](../prompting/#/letter-scoring-langchain) of Example 1 (bis) of the Prompt Engineering lecture, checking _some_ fields of the `LetterInfo` objects it produces

1. __First__, design the __test dataset__: _known_ inputs (the letters), each with the results _expected_ from a correct scoring
    + written by _humans_ (the committee), as a _data file_ ([`test_data.yml`](../lab-snippets/snippets/lecture_validating/test_data.yml)) shared among test suites

{{% multicol %}}
{{% col class="col-6"%}}
{{% code path="static/lab-snippets/snippets/lecture_validating/test_data.yml" %}}
- _adding_ a test case = adding an entry to the file, no code changes
{{% /col %}}
{{% col class="col-6" %}}
{{% small "85%" %}}
- notice that each expectation is meant for a specific _kind_ of check:
    * __exact__ match: names and emails
    * __tolerant__ match: _ranges_ for scores
    * __LLM-as-a-Judge__: _descriptions_ in natural language (e.g. the author's relationship with the applicant), as there are many correct ways to phrase them
- the file is loaded in Python as a list of `dict`s
    * full code [here](../lab-snippets/snippets/lecture_validating/dataset.py):

{{% code path="static/lab-snippets/snippets/lecture_validating/dataset.py" from="6" to="13" %}}

- `yaml.safe_load` (from [PyYAML](https://pyyaml.org/)) parses YAML text into Python `list`s and `dict`s
- `read_letter(case)`, in the same file, reads the text of the case's letter from the running example's `data/` directory
{{% /small %}}
{{% /col %}}
{{% /multicol %}}

{{% /small %}}

---

## Example 1: Testing the Letter Scoring System with DeepEval (pt. 2)

2. Imports: DeepEval runs on top of `pytest`, and the system under test is imported _as is_:

    {{% code path="static/lab-snippets/snippets/lecture_validating/example1/test_letter_scoring.py" from="8" to="20" %}}

    - snippets are regular Python _packages_: the system under test is imported from the [prompting lecture's package](../lab-snippets/snippets/lecture_prompting/example1bis/letter_scoring_langchain.py), with no further configuration
    - `functools.cache` accepts a Python function (`score_letter`) and returns a _cached_ version of it (`score`):
        1. each time `score(l)` is called, the cache checks if the same letter `l` has already been scored
        2. if yes, the cached output is returned; if not, the function `score_letter` is called and the output is cached
    - this approach allows to run multiple tests on the same letter without making multiple LLM calls
    - `pytest.mark.parametrize("case", TEST_CASES, ids=...)` is a _decorator_ (`for_each_case`) making a test run once per test case, passed as the `case` argument; `ids` names each run (after the applicant)
    - `api_key` and `base_url` are re-used from the system under test, so the judge talks to the _same_ provider; DeepEval's classes (`GEval`, `OpenRouterModel`, `SingleTurnParams`, `LLMTestCase`, `assert_test`) are explained in steps 5–6

---

{{< slide id="test-deepeval-deterministic" >}}

## Example 1: Testing the Letter Scoring System with DeepEval (pt. 3)

{{% multicol %}}
{{% col class="col-5" %}}
{{% small "85%" %}}
3. __Deterministic__ scorers are just `pytest` assertions on _some_ fields of the structured output:

    {{% code path="static/lab-snippets/snippets/lecture_validating/example1/test_letter_scoring.py" from="23" to="34" %}}

    - `pytest` _collects_ and runs every `test_*` function: a failing `assert` (or exception) is a failing test
    - `@for_each_case` runs each test once per `case`, i.e. per entry of `test_data.yml`
    - each test _splits_ the case: its `"input"` is scored by the system under test (`info`), its `"expectations"` are what the committee wants (`expected`)
    - names and emails must match _exactly_; scores may vary within a _range_
{{% /small %}}
{{% /col %}}
{{% col class="col-7" %}}
{{< image src="./test-case-anatomy.svg" max-h="72vh" max-w="100%" alt="Runtime content of a test run for Mario Rossi's case. The case is a dict with an input (the letter file name) and expectations written by humans: applicant name Mario Rossi, author name Alessandro Bianchi, author email alessandro.bianchi@example.edu, min score 4, and a relationship description. read_letter turns the input into the letter text, which the system under test, score, turns into the actual output: a LetterInfo Pydantic object with applicant name Mario Rossi, author name and email, and score 5. Below, the deterministic assertions compare actual and expected values field by field: three exact matches in test_names_and_email (applicant name, author name, author email), and a tolerant match in test_score_in_range, 4 <= 5 <= 5, where the missing max_score defaults to 5. All pass. The same happens for Jean Dupont and Mohammed Ali." >}}
{{% /col %}}
{{% /multicol %}}

---

{{< slide id="test-deepeval-relational" >}}

## Example 1: Testing the Letter Scoring System with DeepEval (pt. 4)

{{% multicol %}}
{{% col class="col-5" %}}
{{% small "85%" %}}
4. __Relational__ properties hold _across_ inputs (a.k.a. _metamorphic_ testing): they are robust to the variability of single scores

    {{% code path="static/lab-snippets/snippets/lecture_validating/example1/test_letter_scoring.py" from="37" to="40" %}}

    - _not_ parametrized: a single test, looping over _all_ of `TEST_CASES`
    - `scores` maps each applicant's name to the score of their letter (a _dict comprehension_)
    - no expected score is needed: the assertion only requires Mario Rossi's letter to be (one of) the _best_
    - thanks to the cache, re-scoring the letters costs no LLM calls, if the other tests already scored them
{{% /small %}}
{{% /col %}}
{{% col class="col-7" %}}
{{< image src="./relational-property.svg" max-h="62vh" max-w="100%" alt="Runtime content of test_best_letter_is_mario_rossi. TEST_CASES is the list of the three cases (Mario Rossi, Jean Dupont, Mohammed Ali). Each one goes through the cached system under test, as score(read_letter(c)).score, giving the dict scores = Mario Rossi: 5, Jean Dupont: 4, Mohammed Ali: 2. The relational assertion, scores of Mario Rossi == max(scores.values()), compares outputs with each other rather than with expected values. In this run 5 == max(5, 4, 2) passes; in another run with scores 4, 3, 3 it still passes, as the ranking did not change; in the real run shown later, with scores 85, 3300, 35, it fails since Jean Dupont ranked above Mario Rossi." >}}
{{% /col %}}
{{% /multicol %}}

---

## Example 1: Testing the Letter Scoring System with DeepEval (pt. 5)

5. __LLM-as-a-Judge__, via DeepEval's _G-Eval_ metric: the judge scores (in $[0, 1]$) how much the output satisfies the _criteria_, and the test passes if the score is above the _threshold_

    {{% code path="static/lab-snippets/snippets/lecture_validating/example1/test_letter_scoring.py" from="43" to="62" %}}

    - the judge is a _different_ model than the one under test (set `JUDGE_MODEL` to change it), wrapped in `OpenRouterModel`: DeepEval's adapter for OpenRouter (or any OpenAI-compatible API, via `base_url`)
        * default: `google/gemma-4-31b-it:free`, free, and able to see _images_
        * __pin__ the system under test too (`OPENAI_MODEL`, whose default `openrouter/free` picks a _random_ free model, possibly a Gemma itself): choose one of a _different family_ than the judge (avoiding _self-preference_), e.g. `nvidia/nemotron-3-ultra-550b-a55b:free`, so that runs are _comparable_
    - `evaluation_params` selects, among the fields of a test case (`SingleTurnParams.INPUT`, `.ACTUAL_OUTPUT`, `.EXPECTED_OUTPUT`, ...), which parts of the test case the judge can _see_:
        * _reference-based_ judge (`relationship`): compares the actual output with the _expected_ one, written by humans
        * _reference-free_ judge (`groundedness`): compares the actual output with the _input_, no expectation needed

---

## Example 1: Testing the Letter Scoring System with DeepEval (pt. 6)

6. Judges are used within tests, via `assert_test`, on _test cases_ (`LLMTestCase`) built from _some_ fields of the structured output:

    {{% code path="static/lab-snippets/snippets/lecture_validating/example1/test_letter_scoring.py" from="64" to="74" %}}

    - `LLMTestCase(input=..., actual_output=..., expected_output=...)`: what the judge may see (strings); `assert_test(case, metrics)` runs each metric, and _fails_ the test if some score is below its threshold
    - `model_dump_json(include={...})` serialises _only_ the listed fields of the Pydantic object
    - `relationship_with_applicant` is compared with the _expected_ description
    - `skills`, `strengths`, and `weaknesses` are checked against the _letter_ (are they _grounded_ in it?)

---

## Example 1: Testing the Letter Scoring System with DeepEval (pt. 7)

7. Files of this example, in the [`lab-snippets`]({{< github-url repo="lab-snippets" >}}) repository (cf. [how to set it up, and run snippets](../#/lab-snippets)):

    <div class="highlight"><pre tabindex="0" style="background-color:#f8f8f8;"><code class="nohighlight" data-noescape>lab-snippets/
    ├── data/
    │   ├── <a href="../lab-snippets/data/letter-jean-dupont.txt">letter-jean-dupont.txt</a>               # inputs (running example)
    │   ├── <a href="../lab-snippets/data/letter-mario-rossi.txt">letter-mario-rossi.txt</a>
    │   ├── <a href="../lab-snippets/data/letter-mohammed-ali.txt">letter-mohammed-ali.txt</a>
    │   └── <a href="../lab-snippets/data/__init__.py">__init__.py</a>                          # helpers to locate data files
    ├── snippets/
    │   ├── lecture_prompting/
    │   │   └── example1bis/
    │   │       └── <a href="../lab-snippets/snippets/lecture_prompting/example1bis/letter_scoring_langchain.py">letter_scoring_langchain.py</a>  # system under test
    │   └── lecture_validating/
    │       ├── example1/
    │       │   └── <a href="../lab-snippets/snippets/lecture_validating/example1/test_letter_scoring.py">test_letter_scoring.py</a>       # the test suite
    │       ├── <a href="../lab-snippets/snippets/lecture_validating/dataset.py">dataset.py</a>                       # loads the test dataset
    │       └── <a href="../lab-snippets/snippets/lecture_validating/test_data.yml">test_data.yml</a>                    # test dataset
    └── <a href="../lab-snippets/pyproject.toml">pyproject.toml</a>                           # dependencies of all snippets</code></pre></div>

    - set the environment variables `OPENAI_API_KEY` (and, optionally, `OPENAI_BASE_URL`, `OPENAI_MODEL`, `JUDGE_MODEL`), cf. [Free Access to LLMs](../free-access/)

8. Let's run it (full code [here](../lab-snippets/snippets/lecture_validating/example1/test_letter_scoring.py)), from the project's root directory:

    ```bash
    poetry run python -m snippets -l validating -e 1 -v   # runs pytest on the test suite, with any option given (-v: one line per test)
    ```

    - would the outputs of [Example 1 of the Prompt Engineering lecture](../prompting/#/letter-scoring) pass? __No__: Mohammed Ali's shallow letter got score 4, whereas the committee expects at most 3
        * a test failure is _information_: fix the _prompt_ (e.g. with [Exercise 1 of the Prompt Engineering lecture](../prompting/#/exercise-checklist)), or the _model_, and re-run
    - run the suite _several times_: which tests are _flaky_? Flakiness is a _measure_ of the system's (in)consistency

---

{{< slide id="test-deepeval-output" >}}

## Example 1: Testing the Letter Scoring System with DeepEval (pt. 8)

{{% multicol %}}
{{% col class="col-7" %}}
{{% small "70%" %}}
```text
$ poetry run python -m snippets -l validating -e 1 -v
…/test_letter_scoring.py::test_names_and_email[Mario Rossi] PASSED              [  7%]
…/test_letter_scoring.py::test_names_and_email[Jean Dupont] FAILED              [ 15%]
…/test_letter_scoring.py::test_names_and_email[Mohammed Ali] PASSED             [ 23%]
…/test_letter_scoring.py::test_score_in_range[Mario Rossi] FAILED               [ 30%]
…/test_letter_scoring.py::test_score_in_range[Jean Dupont] FAILED               [ 38%]
…/test_letter_scoring.py::test_score_in_range[Mohammed Ali] FAILED              [ 46%]
…/test_letter_scoring.py::test_best_letter_is_mario_rossi FAILED                [ 53%]
…/test_letter_scoring.py::test_relationship[Mario Rossi] PASSED                 [ 61%]
…/test_letter_scoring.py::test_relationship[Jean Dupont] FAILED                 [ 69%]
…/test_letter_scoring.py::test_relationship[Mohammed Ali] FAILED                [ 76%]
…/test_letter_scoring.py::test_skills_strengths_weaknesses[Mario Rossi] FAILED  [ 84%]
…
__________________ test_score_in_range[Mohammed Ali] __________________
E   AssertionError: assert 35 <= 3
E    +  where 35 = LetterInfo(applicant=ApplicantInfo(name='Mohammed Ali', …), …).score
__________________ test_best_letter_is_mario_rossi ____________________
E   AssertionError: assert 85 == 3300
E    +  where 3300 = max(dict_values([85, 3300, 35]))
__________________ test_relationship[Jean Dupont] _____________________
E   AssertionError: Metrics: Relationship [GEval] (score: 0.5, threshold: 0.7, …
E     reason: … it omits key facts present in the Expected Output: the Master's
E     level of the course and the specific course title (Apprentissage
E     automatique), as well as the temporal sequencing ('then') …)
…
=========== 10 failed, 3 passed, 6 warnings in 1085.58s (0:18:05) ===========
```
{{% /small %}}
{{% /col %}}
{{% col %}}
{{% small "85%" %}}
- An _excerpt_ of a real run (December 2026): system under test `nvidia/nemotron-3-ultra-550b-a55b:free`, judge `baidu/ernie-5.5-flash-preview:free`
- One line per test _and_ per case (thanks to `ids=`), then one section per failure:
    + plain `assert`s: `pytest` shows the _values_ on both sides
    + judges: _score_, _threshold_, and the judge's _reason_
- What this run tells us:
    + scores __85__, __3300__, __35__: the model ignored the 0–5 scale, and `LetterInfo` does not _bound_ `score` (e.g. `Field(ge=0, le=5)` would make Pydantic _reject_ them)
    + `test_names_and_email[Jean Dupont]` failed as the model hit its _output length_ limit (`LengthFinishReasonError`)
    + the `test_skills_strengths_weaknesses` failures were _rate limits_ of the free judge (HTTP 429): _infrastructure_ errors look like failures too, read the reason __before__ changing the prompt
- 18 minutes for 13 tests: free models are _slow_, hence the cache, and few test cases
{{% /small %}}
{{% /col %}}
{{% /multicol %}}

{{% /section %}}

---

{{% section %}}

{{< slide id="evaluate-mlflow" >}}

## Example 1 (bis): Evaluating the Letter Scoring System with MLflow (pt. 1)

1. Same test dataset, rearranged as MLflow wants it: `inputs` (for the system) + `expectations` (for the scorers)

    {{% code path="static/lab-snippets/snippets/lecture_validating/example1bis/evaluate_mlflow.py" from="9" to="23" %}}

    - the system under test is a _function_ (`predict_fn`), called with the `inputs` as keyword arguments
        * `model_dump()` turns the `LetterInfo` object into a plain `dict` (outputs must be _serialisable_, to be logged)

---

{{< slide id="evaluate-mlflow-deterministic" >}}

## Example 1 (bis): Evaluating the Letter Scoring System with MLflow (pt. 2)

{{% multicol %}}
{{% col class="col-6" %}}
{{% small "85%" %}}
2. Deterministic scorers are _functions_ decorated with `@scorer`, whose parameters are _named_ after what they need (`inputs`, `outputs`, `expectations`, `trace`):

    {{% code path="static/lab-snippets/snippets/lecture_validating/example1bis/evaluate_mlflow.py" from="25" to="34" %}}

    - same checks as in [Example 1](#/test-deepeval-deterministic), but no `pytest`: `evaluate` loops over the entries of `data`
    - each entry is _split_: its `inputs` go to `predict_fn`, whose result becomes `outputs`; its `expectations` go to the scorers as they are
    - `outputs` is a plain `dict` (cf. `model_dump()`): fields are accessed as `outputs["author"]["name"]`, not `info.author.name`
    - scorers _return_ verdicts (`True`/`False`) rather than `assert`ing them: a `False` does not stop the evaluation
{{% /small %}}
{{% /col %}}
{{% col class="col-6" %}}
{{< image src="./mlflow-scorer-anatomy.svg" max-h="72vh" max-w="100%" alt="Runtime content of the evaluation of one entry of data, for Mario Rossi. The entry is a dict with inputs (letter_text, the text of the letter) and expectations written by humans: applicant name Mario Rossi, author name Alessandro Bianchi, author email alessandro.bianchi@example.edu, min score 4. The inputs are passed as keyword arguments to predict_fn, the system under test, which calls the LLM and returns a plain dict via model_dump: outputs, with applicant name Mario Rossi, author name and email, and score 5. Below, MLflow calls each @scorer function filling its parameters by name with outputs and expectations: names_and_email compares the three fields with ==, joined by and, and returns True; score_in_range checks 4 <= 5 <= 5 and returns True. Unlike an assert, a scorer returns its verdict, which MLflow logs as feedback on the entry before going on with the other scorers and entries." >}}
{{% /col %}}
{{% /multicol %}}

---

## Example 1 (bis): Evaluating the Letter Scoring System with MLflow (pt. 3)

3. Judges are created via `make_judge`, with _template variables_ in the instructions, and a _structured_ feedback type:

    {{% code path="static/lab-snippets/snippets/lecture_validating/example1bis/evaluate_mlflow.py" from="37" to="54" %}}

    - `{{ expectations }}` makes the judge _reference-based_ (`relationship`), `{{ inputs }}` makes it _reference-free_ (`groundedness`)
    - `generate_rationale_first=True`: rationale _before_ verdict (cf. [chain-of-thought](../prompting/#/letter-tone))
    - `model` is a URI (`<provider>:/<model>`); `base_url` redirects it to any OpenAI-compatible API, and must be the _full_ endpoint (`.../chat/completions`); the key, read from `OPENAI_API_KEY`, is the same as the system under test's
    - `feedback_value_type`: the type of the verdict (cf. [structured outputs](../prompting/#/structured-output)), here a `bool`, so that verdicts are aggregated into pass rates

---

## Example 1 (bis): Evaluating the Letter Scoring System with MLflow (pt. 4)

4. Evaluation is a _single call_, whose results are logged as an MLflow _run_ (named after the current date and time, in ISO format):

    {{% code path="static/lab-snippets/snippets/lecture_validating/example1bis/evaluate_mlflow.py" from="57" to="64" %}}

    - `mlflow.set_experiment(name)`: selects (or creates) the _experiment_, i.e. the group of runs to be compared
    - `mlflow.start_run(run_name=...)`: a context manager opening a _run_, i.e. one execution whose parameters, traces, and results are logged
    - `mlflow.genai.evaluate(...)`: calls `predict_fn` on each entry's `inputs`, then applies every scorer, and logs everything in the run
    - `results.metrics` reports, for each scorer, the _fraction_ of test cases passing it (judges' `True` count as 1)
    - if some scorer does not pass on _every_ test case, the script fails (non-zero exit code), just like a failing test suite

---

## Example 1 (bis): Evaluating the Letter Scoring System with MLflow (pt. 5)

{{% small "90%" %}}

5. Files of this example, in the [`lab-snippets`]({{< github-url repo="lab-snippets" >}}) repository (cf. [how to set it up, and run snippets](../#/lab-snippets)):

    <div class="highlight"><pre tabindex="0" style="background-color:#f8f8f8;"><code class="nohighlight" data-noescape>lab-snippets/
    ├── data/
    │   ├── <a href="../lab-snippets/data/letter-jean-dupont.txt">letter-jean-dupont.txt</a>               # inputs (running example)
    │   ├── <a href="../lab-snippets/data/letter-mario-rossi.txt">letter-mario-rossi.txt</a>
    │   ├── <a href="../lab-snippets/data/letter-mohammed-ali.txt">letter-mohammed-ali.txt</a>
    │   └── <a href="../lab-snippets/data/__init__.py">__init__.py</a>                          # helpers to locate data files
    ├── snippets/
    │   ├── lecture_prompting/
    │   │   └── example1bis/
    │   │       └── <a href="../lab-snippets/snippets/lecture_prompting/example1bis/letter_scoring_langchain.py">letter_scoring_langchain.py</a>  # system under test
    │   └── lecture_validating/
    │       ├── example1bis/
    │       │   └── <a href="../lab-snippets/snippets/lecture_validating/example1bis/evaluate_mlflow.py">evaluate_mlflow.py</a>           # the evaluation
    │       ├── <a href="../lab-snippets/snippets/lecture_validating/dataset.py">dataset.py</a>                       # loads the test dataset
    │       └── <a href="../lab-snippets/snippets/lecture_validating/test_data.yml">test_data.yml</a>                    # test dataset
    └── <a href="../lab-snippets/pyproject.toml">pyproject.toml</a>                           # dependencies of all snippets</code></pre></div>

    - set the environment variables `OPENAI_API_KEY` (and, optionally, `OPENAI_BASE_URL`, `OPENAI_MODEL`, `JUDGE_MODEL`), cf. [Free Access to LLMs](../free-access/)

6. Let's run it (full code [here](../lab-snippets/snippets/lecture_validating/example1bis/evaluate_mlflow.py)), from the project's root directory:

    ```bash
    poetry run python -m snippets -l validating -e 1bis   # prints metrics, e.g. {'score_in_range/mean': 0.67, ...}, then: Failed scorers: [...]
    poetry run mlflow ui                                  # then open http://localhost:5000, to browse runs, traces, and judges' rationales
    ```

{{% /small %}}

---

{{< slide id="evaluate-mlflow-ui" >}}

## Example 1 (bis): Evaluating the Letter Scoring System with MLflow (pt. 6)

{{% multicol %}}
{{% col class="col-6" %}}
{{< image src="./mlflow-ui.png" width="100%" max-h="66vh" alt="Screenshot of the MLflow UI (version 3.17): the trace of Mohammed Ali's letter in a run of the 'letter-scoring' experiment. In the middle, the inputs (system prompt, and the letter to score) and outputs (the extracted JSON) of the call to nvidia/nemotron-3-ultra-550b-a55b:free. On the right, the Assessments panel: feedback from the four scorers (relationship: True; groundedness: False; score_in_range: False; names_and_email: True), with the groundedness judge (baidu/ernie-5.5-flash-preview) expanded to show its rationale, explaining that some weaknesses describe the recommender's limited involvement rather than the applicant; below, the expectations of the test case (applicant_name, author_email, ...)." >}}
{{% /col %}}
{{% col class="col-6" %}}
{{% small "85%" %}}
- `poetry run mlflow ui`, then: _experiment_ `letter-scoring` → _Evaluation runs_ → a run → _Traces_ → a test case
- Each trace shows:
    + what the system under test _received_ and _returned_ (prompt, model, response)
    + the _feedback_ of each scorer: code ones (`<>`) and judges (✧), with the judge's _rationale_
    + the _expectations_ of the test case
- Here, the judge flags weaknesses which are about the _recommender_ (e.g. "no direct supervision"), not about the applicant
- `score_in_range` fails as the model scored the letter __35__ (out of 5!)
- Runs can be _compared_ ("compare to"), e.g. before and after a prompt change
{{% /small %}}
{{% /col %}}
{{% /multicol %}}

---

{{< slide id="evaluate-mlflow-ui-traces" >}}

## Example 1 (bis): Evaluating the Letter Scoring System with MLflow (pt. 7)

{{< image src="./mlflow-ui-evals.png" max-h="45vh" max-w="100%" alt="Screenshot of the MLflow UI (version 3.17), Traces page of the letter-scoring experiment: a table with one row per trace, i.e. per letter scored in each of three evaluation runs (Mario Rossi, Jean Dupont, Mohammed Ali, three times each). Besides duration (12 to 30 seconds), state (OK) and tokens (about 1200 to 1500), there is one column per expectation (applicant_name, author_email, author_name, max_score, min_score, relationship_with_applicant) and one per scorer (groundedness, names_and_email, relationship, score_in_range). names_and_email is True everywhere but once; score_in_range is False everywhere; judges' verdicts vary across runs (True, False, or Yes in an older run), and are empty in the runs where the judge call failed." >}}

{{% small "85%" %}}
- _Traces_ page of the experiment: one row per _trace_, i.e. per letter scored, across __all__ runs (here: 3 runs $\times$ 3 letters)
    + one column per _expectation_ (`applicant_name`, `min_score`, ...) and per _scorer_ (`groundedness`, `names_and_email`, ...)
- Reading the table by _column_ shows how each scorer behaves across letters _and_ runs:
    + `score_in_range` is `False` everywhere: a _systematic_ defect (the model ignores the 0–5 scale), not bad luck
    + `names_and_email` fails only once: a _flaky_ extraction, which only repetition reveals
    + judges' verdicts change across runs for the same letter: both the judged outputs _and_ the judges are _non-deterministic_
    + empty cells: the judge call _failed_ (an error, not a `False`), so there is _no_ verdict; `Yes` instead of `True`: an older run, where verdicts were strings
{{% /small %}}

---

## DeepEval vs. MLflow: analogies and differences

| Aspect | DeepEval | MLflow GenAI |
|---|---|---|
| Mental model | _tests_: pass / fail, in CI | _experiments_: runs to be _compared_ over time |
| Dataset | test cases (`LLMTestCase`), or `pytest` parameters | list of dicts (`inputs`, `expectations`), dataframes, or managed datasets |
| System under test | called by you, inside the test | `predict_fn`, called by the framework (and _traced_) |
| Deterministic scorers | plain `assert`s | `@scorer` functions, returning `bool`, numbers, or `Feedback` |
| LLM judges | `GEval(criteria=..., threshold=...)`, plus many ready-made metrics | `make_judge(instructions=..., feedback_value_type=...)`, plus built-in judges |
| Judge model | `DeepEvalBaseLLM` subclasses (OpenAI, OpenRouter, Ollama, ...) | model URIs (`openai:/...`, `anthropic:/...`), plus `base_url` |
| Results | terminal (+ optional cloud platform) | tracking server + web UI (local, self-hosted, or managed) |
| Best for | _regression_ tests in CI pipelines | _comparing_ prompts / models, and _monitoring_ in production |

- Same _concepts_ (test dataset, deterministic scorers, judges, aggregation), different _workflows_: the two can _coexist_ in a project

{{% /section %}}

---

{{% section %}}

{{< slide id="exercise-all-fields" >}}

## Exercise 1: Complete the Test Suite of the Letter Scoring System (pt. 1)

{{% small "90%" %}}

> __Goal__: the examples above only check _some_ fields of `LetterInfo`; extend _one_ of the two test suites (DeepEval _or_ MLflow, your choice) so that _every_ field is checked

> __Code__: put your solution in [`snippets/lecture_validating/exercise1/`](../lab-snippets/snippets/lecture_validating/exercise1/__init__.py) of [`lab-snippets`](../#/lab-snippets-exercises), and run it via `poetry run python -m snippets -l validating -x 1`

{{% fragment %}}
### TO-DO List
1. start from the [project](#/test-deepeval) of Example 1 (or 1 bis), and list the fields which are _not_ checked yet (cf. the `pydantic` classes in [`letter_scoring_langchain.py`](../lab-snippets/snippets/lecture_prompting/example1bis/letter_scoring_langchain.py)):
    + `ApplicantInfo`: `degree`, `alma_mater`, `attended`
    + `AuthorInfo`: `affiliation`, `position`, `seniority`, `nationality`
    + `LetterInfo`: `application_for`
2. for each field, decide _how_ to check it, and _why_: __exact__ match, __tolerant__ match (normalisation, "contains", ranges, set inclusion, ...), or __LLM-as-a-Judge__ (reference-based or reference-free)
3. read the [letters](../#/running-example) _yourself_, and extend [`test_data.yml`](../lab-snippets/snippets/lecture_validating/test_data.yml) with the expectations for each field of each letter
4. write the corresponding scorers (tests, or `@scorer` functions, or judges), and run the suite
5. for each failure, decide whether the _system_ or the _expectation_ is wrong, and fix the right one
{{% /fragment %}}

{{% /small %}}

---

## Exercise 1: Complete the Test Suite of the Letter Scoring System (pt. 2)

### Decision points and hints

- _Optional_ fields (e.g. `nationality`, `alma_mater`): what is the expected value when the letter does _not_ mention it? How do you write it in YAML?
- _Normalisation_: "Université de Lyon" vs. "University of Lyon", "Associate Professor" vs. "Assoc. Prof.": are they _the same_ for the committee?
- _Scales_: `seniority` is an integer, defined by the field's description: is the description _unambiguous_ for every letter?
- _Lists_ (e.g. `attended`): should every expected item be there? Should _every_ extracted item be expected? Is the _order_ relevant?
- _Cost_: one judge per field and per letter means many requests; could a _single_ judge check several fields at once? What would you lose?

### How to test it?

- deliberately _break_ an expectation in `test_data.yml` (e.g. a wrong affiliation), and check that the suite _catches_ it

> __Solution__: a walkthrough follows in the next (vertical) column — try on your own first!

{{% /section %}}

---

{{% section %}}

{{< slide id="exercise-all-fields-solution" >}}

## Exercise 1: Complete the Test Suite of the Letter Scoring System — Solution

> ⚠️ __Spoiler alert__: the _walkthrough_ of the solution of [Exercise 1](#/exercise-all-fields) is about to start

- do __not__ proceed until you have _attempted_ [the exercise](#/exercise-all-fields) on your own
- press → to _skip_ the walkthrough, ↓ to _see_ it
- the solution is on the `master` branch of [`lab-snippets`](../#/lab-snippets-exercises) (whereas you cloned the `exercises` branch)
- here the __tests are the solution__: the interesting part is the _decisions_ behind each expectation and each check

---

## Exercise 1 — Solution: matching conventions (steps 2–3)

{{% multicol %}}
{{% col class="col-7" %}}
{{% code path="static/lab-snippets/snippets/lecture_validating/exercise1/test_data.yml" from="1" to="16" %}}
{{% /col %}}
{{% col %}}
- _conventions_ decided __once__, for _all_ fields, and written _in the dataset_, where the committee edits it
- a __list__ means "_any of_ these is fine": translations, synonyms, or several admissible values of an _ambiguous_ scale
- `null` means "_not stated_ in the letter": the model must __not__ guess
    + e.g. Mario's `alma_mater`: Bologna is the _author's_ affiliation, not the applicant's university
{{% /col %}}
{{% /multicol %}}

---

## Exercise 1 — Solution: the ambiguous cases

{{% multicol %}}
{{% col class="col-7" %}}
{{% code path="static/lab-snippets/snippets/lecture_validating/exercise1/test_data.yml" from="17" to="36" %}}
{{% /col %}}
{{% col %}}
- reading the letters _yourself_ reveals __ambiguity__ the prompt never resolved:
    + "maîtresse de conférences" → `seniority` 1, 2, _or_ 3?
    + Mohammed's `alma_mater` is _implied_, not stated: both `null` and Amman are fine
    + "Amman, Jordan" is the _author's address_, not their _nationality_
- each ambiguity is _either_ accepted in the expectations (lists) _or_ fixed in the _field description_ of the prompt
{{% /col %}}
{{% /multicol %}}

---

## Exercise 1 — Solution: re-use and tolerant matching (steps 2–3)

{{% multicol %}}
{{% col class="col-7" %}}
{{% code path="static/lab-snippets/snippets/lecture_validating/exercise1/test_all_fields.py" from="14" to="38" %}}
{{% /col %}}
{{% col %}}
- Example 1's tests are _imported_, hence _collected_ and run here too, and share the same _cached_ `score`: one LLM call per letter, for __all__ tests
- `normalise` handles _case_, _accents_, _punctuation_:
    + `unicodedata.normalize("NFKD", ...)` splits "é" into "e" + accent, then `.encode("ascii", "ignore")` drops the accent
    + `str.maketrans` + `translate` turn every `string.punctuation` char into a blank
- `matches` adds _containment_ ("University of Bologna" ⊇ "bologna") and the list / `null` conventions
- some models write `"unknown"` instead of `None`: accepted as _empty_ (a choice: you may want to forbid it)
{{% /col %}}
{{% /multicol %}}

---

## Exercise 1 — Solution: one test per group of fields (step 4)

{{% multicol %}}
{{% col class="col-7" %}}
{{% code path="static/lab-snippets/snippets/lecture_validating/exercise1/test_all_fields.py" from="41" to="68" %}}
{{% /col %}}
{{% col %}}
- __tolerant__ match for free-text fields; __set inclusion__ for `attended` (order and extra courses don't matter); __exact__ match among admissible values for `seniority`
- _parametrised_ over fields too (stacked `parametrize` decorators = every letter $\times$ every field): a failure names the _letter_ __and__ the _field_
- __no LLM-as-a-Judge__ needed: all these fields are _short facts_, which code checks cheaply and _deterministically_
    + judges stay where they were (relationship, groundedness), cf. the _cost_ hint
{{% /col %}}
{{% /multicol %}}

---

## Exercise 1 — Solution: Project Structure

Files of this solution, in the [`lab-snippets`]({{< github-url repo="lab-snippets" >}}) repository (branch `master`):

<div class="highlight"><pre tabindex="0" style="background-color:#f8f8f8;"><code class="nohighlight" data-noescape>lab-snippets/
├── data/
│   ├── <a href="../lab-snippets/data/letter-jean-dupont.txt">letter-jean-dupont.txt</a>               # inputs (running example)
│   ├── <a href="../lab-snippets/data/letter-mario-rossi.txt">letter-mario-rossi.txt</a>
│   └── <a href="../lab-snippets/data/letter-mohammed-ali.txt">letter-mohammed-ali.txt</a>
└── snippets/
    ├── lecture_prompting/
    │   └── example1bis/
    │       └── <a href="../lab-snippets/snippets/lecture_prompting/example1bis/letter_scoring_langchain.py">letter_scoring_langchain.py</a>  # system under test
    └── lecture_validating/
        ├── example1/
        │   └── <a href="../lab-snippets/snippets/lecture_validating/example1/test_letter_scoring.py">test_letter_scoring.py</a>       # Example 1's tests (re-used)
        ├── exercise1/
        │   ├── <a href="../lab-snippets/snippets/lecture_validating/exercise1/test_all_fields.py">test_all_fields.py</a>           # the complete test suite
        │   └── <a href="../lab-snippets/snippets/lecture_validating/exercise1/test_data.yml">test_data.yml</a>                # expectations for the other fields
        ├── <a href="../lab-snippets/snippets/lecture_validating/dataset.py">dataset.py</a>                       # loads Example 1's test dataset
        └── <a href="../lab-snippets/snippets/lecture_validating/test_data.yml">test_data.yml</a>                    # Example 1's test dataset</code></pre></div>

```bash
poetry run python -m snippets -l validating -x 1 -v   # runs pytest on the complete suite, with any option given
```

- then _break_ an expectation (e.g. a wrong `affiliation`) and check that the suite _catches_ it

{{% /section %}}

---

{{% section %}}

{{< slide id="exercise-id-tests" >}}

## Exercise 2: Testing Infrastructure for ID Document Extraction (pt. 1)

{{% small "90%" %}}

> __Goal__: the committee wants _evidence_ that the extractor of [Exercise 2 of the Prompt Engineering lecture](../prompting/#/exercise-id-documents) is reliable, and wants to be _warned_ whenever a change in prompt or model makes it worse

> __Code__: put your solution in [`snippets/lecture_validating/exercise2/`](../lab-snippets/snippets/lecture_validating/exercise2/__init__.py) of [`lab-snippets`](../#/lab-snippets-exercises), and run it via `poetry run python -m snippets -l validating -x 2`

{{% fragment %}}
### TO-DO List
1. __first__, design a __test dataset__ from the 3 passports of the [running example](../#/running-example): for each picture, write down the _expected_ values of all fields (name, nationality, date of birth, ID number, expiration date)
2. pick a framework (DeepEval _or_ MLflow), and write __deterministic scorers__:
    + _exact match_ for ID numbers and dates, _normalised_ match for names and nationality (case, accents, order of words)
    + _invariants_: date of birth < expiration date, candidate is of age, etc.
3. measure __consistency__: run the extractor $N$ times per picture, and report the _agreement rate_ per field
    + compare single queries vs. _majority voting_ (as in Exercise 2 of the Prompt Engineering lecture): does voting improve _accuracy_?
4. add an __LLM-as-a-Judge__ _only_ where code can't help (e.g. "is the document _legible_ enough to trust the extraction?"), and _validate_ it against your own judgement
5. run the suite with at least __two models__, and write down which one you'd pick, and why (cf. the [Governance lecture](../governance/#/compare-models))
{{% /fragment %}}

{{% /small %}}

---

## Exercise 2: Testing Infrastructure for ID Document Extraction (pt. 2)

### Decision points and hints

- _Where_ should the test dataset live? (code, YAML/JSON file, a managed dataset?) Who is allowed to change it?
- _Tolerance_: which fields must be exactly right, and which ones may be _flagged_ for human review instead?
- _Cost_: $N$ samples $\times$ 3 pictures $\times$ $M$ models $\times$ (1 + judge) requests: keep $N$ small while developing, and use `:free` models (cf. [Free Access to LLMs](../free-access/))
- _Flakiness_: a test that fails 1 time out of 10 is telling you something; consider asserting on _rates_ (e.g. "at least 4 out of 5 runs are correct") rather than on single runs
- Do __not__ cache LLM responses while measuring consistency (cf. [Exercise 1 of the LLM-as-a-Service lecture](../llmaas/#/exercise-caching))

### How to test it?

- deliberately _break_ the system (e.g. remove the field descriptions from the Pydantic class, or use a tiny model) and check that the suite _catches_ it
- run it in CI (e.g. GitHub Actions), with the API key stored as a _secret_

> __Solution__: a walkthrough follows in the next (vertical) column — try on your own first!

{{% /section %}}

---

{{% section %}}

{{< slide id="exercise-id-tests-solution" >}}

## Exercise 2: Testing Infrastructure for ID Document Extraction — Solution

> ⚠️ __Spoiler alert__: the _walkthrough_ of the solution of [Exercise 2](#/exercise-id-tests) is about to start

- do __not__ proceed until you have _attempted_ [the exercise](#/exercise-id-tests) on your own
- press → to _skip_ the walkthrough, ↓ to _see_ it
- the solution is on the `master` branch of [`lab-snippets`](../#/lab-snippets-exercises) (whereas you cloned the `exercises` branch)
- here the __tests are the solution__: the extractor under test is the one of [Exercise 2 of the Prompt Engineering lecture](../prompting/#/exercise-id-documents), unchanged

---

## Exercise 2 — Solution: the test dataset (step 1)

{{% multicol %}}
{{% col class="col-7" %}}
{{% code path="static/lab-snippets/snippets/lecture_validating/exercise2/passports.yml" from="1" to="11" %}}
{{% code path="static/lab-snippets/snippets/lecture_validating/exercise2/test_id_extraction.py" from="25" to="34" %}}
{{% /col %}}
{{% col %}}
- a __YAML file__, written by _looking_ at the pictures, _before_ testing: the committee reviews it without touching code
- _which_ zone is the truth? The _visual_ one: the machine-readable zone of Mario's passport _disagrees_ on the expiry date
- `legible`: _human_ judgement, used later to _validate_ the judge
- `SAMPLES` (env var, default 3) is $N$; `IDDocumentInfo.model_fields` lists the _names_ of the fields of the Pydantic class
- `sample` (from [Exercise 2 of the Prompt Engineering lecture](../prompting/#/exercise-id-documents)) queries the model $N$ times on the picture in `data.DIR` (the running example's `data/` directory)
- `samples_of` caches samples __within__ a run only: caching _across_ runs would _hide_ the variance we want to measure
{{% /col %}}
{{% /multicol %}}

---

## Exercise 2 — Solution: deterministic scorers (step 2)

{{% multicol %}}
{{% col class="col-7" %}}
{{% code path="static/lab-snippets/snippets/lecture_validating/exercise2/test_id_extraction.py" from="37" to="59" %}}
{{% /col %}}
{{% col %}}
- __exact__ match for ID numbers (up to blanks and case) and dates (`date` objects on both sides: the _format_ is irrelevant)
- _normalised_ match for names (and nationality): a __set__ of words, so "DUPONT Jean" = "Jean Dupont"
- `vote(samples)` returns the _voted_ object, and the _agreement_ rate of each field (cf. Prompt Engineering's Exercise 2)
- the test checks the _voted_ result, i.e. the system __as the committee uses it__; `agreement` in the message tells _how sure_ it was
{{% /col %}}
{{% /multicol %}}

---

## Exercise 2 — Solution: invariants, consistency, voting (steps 2–3)

{{% multicol %}}
{{% col class="col-7" %}}
{{% code path="static/lab-snippets/snippets/lecture_validating/exercise2/test_id_extraction.py" from="62" to="85" %}}
{{% /col %}}
{{% col %}}
- _invariants_ hold whatever the expected values: checked on __every__ sample
- consistency is asserted on __rates__ (≥ 2/3 agreement), not on single runs: fewer _flaky_ failures
- voting vs. single queries is a _measure_ more than a requirement: it fails only if voting makes things __worse__
    + read the printed accuracies with `-s` (`pytest` option: do not _capture_ `print` outputs)
{{% /col %}}
{{% /multicol %}}

---

## Exercise 2 — Solution: a validated LLM-as-a-Judge (step 4)

{{% multicol %}}
{{% col class="col-7" %}}
{{% code path="static/lab-snippets/snippets/lecture_validating/exercise2/test_id_extraction.py" from="88" to="103" %}}
{{% /col %}}
{{% col %}}
- _legibility_ is the only property __code can't check__: hence the only judge
- `reasoning` comes _before_ `legible`: the judge explains, then decides (and the explanation is the failure message)
- the test does __not__ trust the judge: it checks the judge _agrees_ with __human__ judgement (`legible` in the dataset)
- ideally a _different_ model than the system under test, but few free models accept images
{{% /col %}}
{{% /multicol %}}

---

## Exercise 2 — Solution: Project Structure

Files of this solution, in the [`lab-snippets`]({{< github-url repo="lab-snippets" >}}) repository (branch `master`):

<div class="highlight"><pre tabindex="0" style="background-color:#f8f8f8;"><code class="nohighlight" data-noescape>lab-snippets/
├── data/
│   ├── <a href="../lab-snippets/data/passport-jean-dupont.png">passport-jean-dupont.png</a>             # inputs (running example)
│   ├── <a href="../lab-snippets/data/passport-mario-rossi.png">passport-mario-rossi.png</a>
│   └── <a href="../lab-snippets/data/passport-mohammed-ali.png">passport-mohammed-ali.png</a>
└── snippets/
    ├── lecture_prompting/
    │   └── exercise2/
    │       └── <a href="../lab-snippets/snippets/lecture_prompting/exercise2/id_extraction.py">id_extraction.py</a>             # system under test (sample, vote)
    └── lecture_validating/
        └── exercise2/
            ├── <a href="../lab-snippets/snippets/lecture_validating/exercise2/passports.yml">passports.yml</a>                # test dataset
            └── <a href="../lab-snippets/snippets/lecture_validating/exercise2/test_id_extraction.py">test_id_extraction.py</a>        # the test suite</code></pre></div>

```bash
VISION_MODEL=<model 1> poetry run python -m snippets -l validating -x 2 -v -s   # -s shows agreement rates and accuracies
VISION_MODEL=<model 2> poetry run python -m snippets -l validating -x 2 -v -s   # step 5: run once per model, compare the reports
```

- `SAMPLES` (default 3) sets $N$; `JUDGE_MODEL` the judge (must accept images)

{{% /section %}}

---

## What's next?

- So far, the LLM only _reads_ and _writes_ text (or JSON), and we know how to _measure_ how well it does so
- Next, we'll let it __act__: calling _tools_ (functions) to get data or change the world, i.e. building __agents__
    + structured output is the _enabling_ technology: a tool call is nothing but a structured output, matching the tool's _signature_

---

{{% section %}}

{{< slide id="check-your-understanding" >}}

{{% import path="reusable/check-your-understanding.md" %}}

---

## Check your understanding (1/4)

### Designing evaluations

{{% small "80%" %}}

1. [_notions, theoretical_] What makes generative software difficult to test? Describe the ingredients of an evaluation and explain how evaluations relate to ordinary unit tests.

2. [_know-how, theoretical_] How would you construct a representative test dataset for a document-processing application? Discuss how to establish expectations when the source is ambiguous, incomplete, or internally contradictory.

3. [_reasoning, theoretical_] How would you choose between deterministic checks, similarity metrics, an LLM judge, and human assessment? Give examples where a convenient metric would measure the wrong thing.

4. [_know-how, theoretical_] How would you check extracted facts without rejecting harmless differences in their representation? Explain when exact matching, normalisation, ranges, or set-based comparisons are appropriate, and how excessive tolerance could hide errors.

5. [_notions, theoretical_] What are invariants and relational or metamorphic tests? Give examples useful for generative software, and explain what they can establish when no single expected answer is available.

{{% /small %}}

---

## Check your understanding (2/4)

### Evaluating with LLM judges

{{% small "80%" %}}

6. [_know-how, theoretical_] How would you design an LLM judge for a quality criterion that is difficult to check with code? Explain what evidence it needs and how its rubric and output should be structured.

7. [_reasoning, theoretical_] What changes when a judge grades one answer rather than compares two, or judges with rather than without a reference answer? Discuss how these choices affect the conclusions you can draw.

8. [_know-how, theoretical_] How would you detect and reduce position bias, verbosity bias, and self-preference in an LLM judge? Would using a stronger model or requesting a rationale be enough to trust its verdicts?

9. [_reasoning, theoretical_] How would you validate an LLM judge against human assessments? Explain why raw agreement can be misleading and what a chance-corrected measure such as Cohen's kappa adds.

{{% /small %}}

---

## Check your understanding (3/4)

### Interpreting evidence

{{% small "80%" %}}

10. [_reasoning, theoretical_] An application passes every case in a small test dataset. What can you conclude about its reliability? Discuss uncertainty and the difference between testing more inputs and repeating the same inputs more times.

11. [_know-how, theoretical_] How would you compare two versions of a generative application fairly? Explain why paired results on individual cases can tell you more than comparing two average scores.

12. [_reasoning, theoretical_] What is the difference between accuracy and consistency? How would you establish whether majority voting improves a document extractor rather than merely making it more consistent?

13. [_reasoning, theoretical_] When is caching generated outputs useful during evaluation, and when does it invalidate what you are trying to measure? Distinguish reusing a sample across several checks from treating repeated cache hits as independent runs.

{{% /small %}}

---

## Check your understanding (4/4)

### Evaluation in a software project

{{% small "80%" %}}

14. [_reasoning, practical_] Compare the test-oriented approach of DeepEval with the experiment-tracking approach of MLflow. What concepts do they share, and when might you use either or both in a project?

15. [_know-how, practical_] How would you build an evaluation suite for an application that extracts facts and writes explanations? Using DeepEval or MLflow, describe how you would connect the dataset, system under test, scorers, and report so that failures can be investigated.

16. [_know-how, theoretical_] When an evaluation fails, how would you decide whether the application, the expectation, or the scorer is wrong? How would you check that a suite which always passes can actually detect defects?

17. [_know-how, practical_] How would you use evaluations to detect regressions in CI? Discuss intermittent failures, acceptance thresholds, API costs and credentials, and the information needed to compare runs over time.

{{% /small %}}

{{% /section %}}

---

{{% import path="reusable/back.md" %}}
