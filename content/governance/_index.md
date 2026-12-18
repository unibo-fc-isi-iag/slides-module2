+++

title = "[IAg] AI Governance 101"
description = "Trade-offs, regulation, and technology selection for LLM-based software"
outputs = ["Reveal"]

+++

# AI Governance 101

{{% import path="reusable/footer.md" %}}

---

## Outline

1. What is _AI governance_, and why should engineers care?
2. _Where_ should the model run? (cloud vs. on-premises)
3. _Regulation_: GDPR, EU AI Act, national law, UniBo policy
4. _Open_ models, licensing, and "sovereignty"
5. _Which technique_? Prompting vs. RAG vs. fine-tuning vs. agents
6. _Which model_? Selection, documentation, and evaluation
7. _Responsibility_ remains human: enveloping and biases in AI use

(with two exercises, on [comparing models](#/compare-models) and on a [decision record](#/decision-record))

---

{{% section %}}

{{< slide id="governance-concept" >}}

## What is _AI governance_?

- __AI governance__ = the set of _decisions_, _policies_, and _controls_ determining
    + _which_ AI systems (models, providers, techniques) an organisation uses,
    + _how_ and _where_ they are deployed,
    + _who_ is accountable for their outputs, and
    + how they are _monitored_ over time
- It is __not__ (only) a legal matter: most governance decisions are _engineering_ decisions, taken (often implicitly) while designing the system
    + e.g. choosing a provider, a model, a deployment option, or whether a human reviews the outputs
- Making these decisions _explicit_, _motivated_, and _documented_ is what distinguishes governance from improvisation

---

## The five dimensions of the trade-off

Every choice about an AI-powered system implies a trade-off among:

1. __Quality__: how _good_ (accurate, reliable, consistent) are the outputs for the task at hand?
2. __Cost__: how much do _development_, _operation_ (per request, per month), and _maintenance_ cost?
3. __Control__: how much can we _inspect_, _customize_, _reproduce_, and _keep running_ the system, regardless of third parties?
4. __Compliance__: does the system respect _laws_ (e.g. GDPR, AI Act), _contracts_, and _internal policies_?
5. __Time-to-market__: how quickly can we _ship_ (and _change_) the system?

{{< image src="./tradeoff-radar.svg" max-h="45vh" alt="Radar chart comparing a frontier cloud API and a small open model on-premises on quality, cost, control, compliance and time-to-market: neither dominates" >}}

{{% fragment %}}
> There is __no__ option dominating all the others: governance is about choosing the _right compromise_ for the _use case_ at hand, and __writing down why__
{{% /fragment %}}

---

## Running example: a governance perspective

Recall the [running example](../#/running-example) (PhD admission committee assistant):

- __Data__: passports, transcripts, and presentation letters of the candidates
    + these are _personal data_ (even _identity documents_!)
- __Task__: extract information, summarise, and _score_ candidates
    + outputs contribute to decisions affecting people's _access to education_
- __Stakeholders__: candidates, committee members, the university (as the responsible organisation), the AI provider(s)

{{% fragment %}}
### Governance questions (to be answered throughout this lecture)

- Can we send these documents to a cloud provider? Under which conditions?
- Is this system subject to specific regulations? Which obligations follow?
- Should the committee blindly trust the scores? Who is accountable for them?
- Which model, technique, and deployment option are appropriate? How do we _justify_ the choice?
{{% /fragment %}}

{{% /section %}}

---

{{% section %}}

{{< slide id="deployment-options" >}}

## Where should the model run? The general concept

Three main __deployment options__, differing in _who_ runs the model, and _where_ data goes:

1. __Proprietary cloud API__: the model is owned _and_ run by its provider (e.g. OpenAI, Anthropic, Google)
    + you only get an _API_; data is processed on the provider's infrastructure
2. __Open model, hosted by a third party__: an open-weight model run by a cloud provider or aggregator (e.g. via Open Router, Hugging Face Inference Endpoints, cloud GPU rental)
    + same model could be moved elsewhere; data still leaves your premises
3. __On-premise__ (a.k.a. _self-hosted_, _local_): an open-weight model run on _your own_ hardware (e.g. via Ollama, vLLM)
    + data never leaves your premises; you are responsible for hardware, operation, and updates

(cf. [on-premises vs. on-cloud](../llmaas/#/ollama) in the LLM-as-a-Service lecture)

---

## Where should the model run? An intuitive example

{{< image src="./deployment-options.svg" max-h="70vh" alt="The same admission pipeline under three deployment options (proprietary cloud API, hosted open model, on-premises): whether the candidates' documents leave the university boundary, who pays for what, and who can see the data" >}}

---

## Deployment options: comparison

{{% small "85%" %}}

| | Proprietary cloud API | Hosted open model | On-premises |
|---|---|---|---|
| __Quality__ | highest (frontier models) | good (best open models lag the frontier) | limited by the hardware (smaller models) |
| __Cost structure__ | pay per token, no fixed costs; cheap at low volumes | pay per token or per GPU-hour, often cheaper for open models | hardware purchase + energy + staff; ~zero marginal cost, cheap only at high and _steady_ volumes |
| __Scalability__ | virtually unlimited (within rate limits) | high | bounded by owned hardware |
| __Control__ | low: models may change or be retired; no access to weights | medium: model is portable, provider is replaceable | full: versions pinned, runs offline |
| __Privacy & compliance__ | data processed by provider: DPA, transfer safeguards, retention, foreign jurisdiction (e.g. the US CLOUD Act) | same concerns; an EU provider avoids the transfer _only if_ processing (incl. sub-processors and remote access) stays in the EEA, and still needs a DPA | data stays in-house |
| __Lock-in__ | high (proprietary features, prices) | low | low (but lock-in on hardware skills) |
| __Time-to-market__ | minutes | hours to days | days to weeks (procurement, setup) |
| __Footprint__ | energy per token hidden in the price | as for cloud APIs | power use _measurable_ (and billed to you) |

- Energy matters: e.g. generative tasks cost orders of magnitude more energy than task-specific models ([Luccioni et al., 2024](https://arxiv.org/abs/2311.16863)); GPAI providers must document energy consumption (AI Act Art. 53, Annex XI)
- _Hybrid_ solutions are common: e.g. _on-premise_ for sensitive data, _cloud_ for the rest; or a _gateway_ routing requests according to data sensitivity
- Whatever the option, responsibility stays with __you__: e.g. as _deployer_ under the AI Act, and as _data controller_ under the GDPR

{{% /small %}}

---

{{< slide id="cost-example" >}}

## Deployment options: a worked cost example

{{% small "75%" %}}

Let's estimate the yearly cost of the running example, under explicit (and rough) __assumptions__:
- 500 applications per year; each one = passport picture + transcript + letter ≈ 6k input tokens, plus ~1k tokens of prompts
- 5 requests per application (extraction, validation, scoring, ...) $\implies$ ~35k _input_ + ~5k _output_ tokens per application
- hence, per year: __17.5M input__ + __2.5M output__ tokens

| Option | Price (USD per 1M input / output tokens) | Yearly cost |
|---|---|---|
| frontier proprietary model (e.g. [Claude Opus 5.5](https://platform.claude.com/docs/en/about-claude/pricing)) | \\$4 / \\$20 | 17.5 × 4 + 2.5 × 20 ≈ __\\$120__ |
| small proprietary model (e.g. [Claude Haiku 4.5](https://platform.claude.com/docs/en/about-claude/pricing)) | \\$1 / \\$5 | ≈ __\\$30__ |
| hosted open model, in the EU (e.g. Mistral Small 4, multimodal, Apache 2.0, on Mistral's [La Plateforme](https://mistral.ai/pricing)) | \\$0.15 / \\$0.60 | 17.5 × 0.15 + 2.5 × 0.6 ≈ __\\$4__ |
| rented GPU, on demand (e.g. 24 GB GPU on [RunPod](https://www.runpod.io/pricing)) | ~\\$0.35–0.75 per hour | ≈ __\\$5–20__: a few hours with _batched_ inference (e.g. vLLM), ~30 hours at ~25 output tokens/s on a single stream (+ setup effort) |
| on-premises (a 24 GB GPU workstation) | ~€2–2.5k for the GPU alone | __€2.5k+__ upfront, + energy, + maintenance |

(prices as of September 2026: they change every few months, always re-check them)

{{% /small %}}

{{% fragment %}}
> At _this_ scale, __cost is not the deciding factor__: compliance and control are. Things change at scale: e.g. an 80 GB GPU rented 24/7 costs ~\\$2k/month, as much as ~100M _output_ tokens of a frontier model per month. The __break-even__ depends on _volume_, _utilization_, and _model size_ (next slide)
{{% /fragment %}}

---

{{< slide id="cost-breakeven" >}}

## The break-even, at a glance

{{< image src="./cost-breakeven.svg" max-h="58vh" alt="Yearly cost as a function of tokens processed per year, on log scales: pay-per-use options (frontier proprietary, small proprietary, open model hosted in the EU) are rising lines, fixed-cost options (80 GB GPU rented 24/7, about 24 thousand dollars per year; on-premises workstation, about 1,200 dollars per year) are flat. The running example, about 20 million tokens per year, lies far to the left of every break-even point: the workstation beats the frontier model from about 200 million tokens per year, the EU-hosted open model only from about 6 billion" >}}

- Fixed costs do not grow with volume, but have a maximum _capacity_, and hidden costs (_staff_, maintenance)
- W.r.t. an open model hosted in the EU, on-premises pays off only at volumes __hundreds of times__ larger than the running example's

{{% /section %}}

---

# Regulatory framework

---

{{% section %}}

{{< slide id="regulation" >}}

## Regulation: the general picture

AI-powered software is subject to (at least) four _layers_ of rules, each with a different _object_:

1. the __GDPR__ ([Reg. (EU) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj)) regulates the processing of __personal data__, whatever the technology
2. the __EU AI Act__ ([Reg. (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)) regulates __AI systems__ (by _risk_ of their _use_) and __general-purpose AI models__
3. __national laws__, e.g. the Italian AI law ([Legge 132/2025](https://www.gazzettaufficiale.it/eli/id/2025/09/25/25G00143/sg))
4. __institutional policies__, e.g. the [UniBo GenAI policy](https://www.unibo.it/it/ateneo/statuto-norme-strategie-bilanci/intelligenza-artificiale)

plus _contracts_ (e.g. providers' terms of service, data processing agreements) and _licenses_ (of models, and of data)

{{< image src="./regulation-layers.svg" max-h="45vh" alt="Nested layers of rules around an LLM-powered application (licences and terms of service, UniBo policy, Italian Law 132/2025, EU AI Act, GDPR), each paired with the question it answers" >}}

> Disclaimer: this is an _engineer's_ overview, __not__ legal advice: in real projects, involve your organisation's _legal office_ and _Data Protection Officer_ (DPO)

---

## GDPR for LLM-powered applications: key concepts

{{% small "90%" %}}

- __Personal data__ = any information about an identified or identifiable person (e.g. names, passports, grades, _letters about someone_)
- __Controller__ (who decides _why_ and _how_ data is processed: e.g. the University) vs. __processor__ (who processes data _on behalf_ of the controller: e.g. the LLM provider)
    + a __Data Processing Agreement__ (DPA, [Art. 28](https://gdpr-info.eu/art-28-gdpr/)) with the provider is _mandatory_; its _sub-processors_ (e.g. the hosting cloud) are part of the chain to check
- __Principles__ ([Art. 5](https://gdpr-info.eu/art-5-gdpr/)): lawfulness, purpose limitation, __data minimisation__ (send the LLM only what it needs!), accuracy, storage limitation, security
    + _privacy by design and by default_ ([Art. 25](https://gdpr-info.eu/art-25-gdpr/)): e.g. strip or pseudonymise personal data before sending prompts
    + _storage limitation_ vs. logging: logs kept ≥ 6 months (AI Act Art. 26(6)) contain personal data, so GDPR still applies: define a _retention period_ (e.g. the appeal window + 6 months), then delete or _anonymise_ (pseudonymised data are still personal data)
- __International transfers__ ([Chapter V](https://gdpr-info.eu/chapter-5/)): data leaving the European Economic Area (EEA) need an _adequacy decision_ (e.g. the [EU–US Data Privacy Framework](https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection/eu-us-data-transfers_en), upheld by the General Court in 2025, appeal pending) or other safeguards (e.g. standard contractual clauses)
    + a European _brand_ alone does not tell where data are actually processed
- __Data Protection Impact Assessment__ (DPIA, [Art. 35](https://gdpr-info.eu/art-35-gdpr/)): required for high-risk processing, e.g. new technologies used to _evaluate_ or _score_ people
- __Automated decisions__ ([Art. 22](https://gdpr-info.eu/art-22-gdpr/)): people have the right __not__ to be subject to decisions based _solely_ on automated processing, with legal or similarly significant effects
    + e.g. an admission _rejection_ decided by an LLM alone
- About the __models__ themselves: [EDPB Opinion 28/2024](https://www.edpb.europa.eu/documents/opinion-of-the-board-art-64/opinion-282024-on-certain-data-protection-aspects-related-to_en) states that a model trained on personal data is _anonymous_ only if extracting those data is very unlikely, and that an _unlawfully_ developed model may taint its later use

{{% /small %}}

---

## GDPR in practice: providers and enforcement

{{% small "85%" %}}

### What providers offer (as of September 2026)

| Provider | EU data residency | Zero data retention (ZDR) |
|---|---|---|
| [OpenAI](https://help.openai.com/en/articles/10503543-data-residency-for-the-openai-api) | yes (new projects, EU regional endpoints, surcharge) | for eligible customers, upon agreement |
| [Anthropic](https://platform.claude.com/docs/en/manage-claude/data-residency) | not on the first-party API; yes via cloud partners (AWS Bedrock, Google Vertex) | upon agreement |
| [Google Vertex AI](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/data-residency) | yes (EU multi-region) | yes, disabling default caching |
| [Microsoft Azure](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types) | yes ("Data Zone EU" deployments) | upon request (modified abuse monitoring) |
| [Mistral](https://docs.mistral.ai/inference/regional-inference) | yes (EU or US regional inference) | upon request (default: 30 days retention for abuse monitoring) |

- _Free tiers_ and _consumer_ apps often allow providers to use your data for _training_: never send personal data there

### The Italian Data Protection Authority (Garante) at work

- [March 2023](https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/9870847): ChatGPT temporarily _blocked_ in Italy (lawful basis, transparency, age verification), then reopened under [conditions](https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/9874751)
- [December 2024](https://www.garanteprivacy.it/home/docweb/-/docweb-display/docweb/10085432): €15M fine to OpenAI, later _annulled_ by the Court of Rome (March 2026) since the competent authority was the Irish one (_one-stop-shop_ mechanism)
- [January 2025](https://www.garanteprivacy.it/web/guest/home/docweb/-/docweb-display/docweb/10098477): urgent _limitation_ of processing for DeepSeek

{{% /small %}}

---

{{< slide id="provider-chain" >}}

## Who sees the data? The provider chain

{{< image src="./provider-chain.svg" max-h="25vh" alt="The provider chain: the organisation (data controller) sends data to an aggregator (e.g. Open Router, USA; ToS and DPA signed by the organisation), which forwards them to an inference provider (e.g. Together AI, USA, or Scaleway, EU; contract with the aggregator), which runs the weights of a model developer (e.g. Qwen3, Alibaba, China; only the weights' licence). Data flow through the first three; the developer does not see them" >}}

{{% small "85%" %}}

| Kind | What they offer | Examples | Contract with |
|---|---|---|---|
| __Primary providers__ (model developers) | their _own_ models, via their own API (and apps) | OpenAI, Anthropic, Google, Mistral, DeepSeek | the developer |
| __Inference providers__ | (others') _open-weights_ models, run on their own hardware | Together AI, Groq, Fireworks, DeepInfra, EU clouds (e.g. Scaleway, OVHcloud) | whoever hosts the model |
| __Cloud platforms__ (hyperscalers) | many models (proprietary _and_ open) in a cloud ecosystem | Azure AI Foundry, AWS Bedrock, Google Vertex AI | the cloud provider |
| __Aggregators__ (routers) | _one_ API and _one_ bill for models of _many_ providers | [Open Router](../llmaas/#/open-router) | the aggregator (and, indirectly, each upstream provider) |

- The _same_ open-weight model is reachable in _many_ ways: compare __price__, __latency__, __data location__, and __terms__ (e.g. retention, training on your data)
- Each hop adds a __contract__ and, potentially, a __jurisdiction__: ask _where_ data are processed, not only _who_ trained the model

{{% /small %}}

---

## EU AI Act: a risk-based approach

{{% multicol %}}
{{% col class="col-8" %}}

{{% small "70%" %}}

__Criterion__: what matters is the system's _intended purpose_, not its technology; check _prohibited_ uses first, then _high-risk_ classification and _transparency_ duties __separately__ (they may both apply)

- __Unacceptable risk__ $\rightarrow$ _prohibited_ ([Art. 5](https://artificialintelligenceact.eu/article/5/))
    + _if_ the use is in the __closed list__ of Art. 5: e.g. social scoring, manipulative techniques, __emotion recognition__ in workplaces and __education__, untargeted scraping of facial images
- __High risk__ $\rightarrow$ strict _obligations_ ([Art. 6](https://artificialintelligenceact.eu/article/6/))
    + _if_ it is a __safety component__ of a product already subject to third-party certification ([Annex I](https://artificialintelligenceact.eu/annex/1/): machinery, medical devices, ...), _or_ it is used in an __area listed__ in [Annex III](https://artificialintelligenceact.eu/annex/3/): biometrics, critical infrastructure, __education__, employment, credit and essential services, law enforcement, migration, justice
    + e.g. in __education__: _determine access or admission_ (point 3(a)), _evaluate learning outcomes_ (3(b)), _proctor_ exams (3(d))
    + _exception_ ([Art. 6(3)](https://artificialintelligenceact.eu/article/6/)): merely _procedural_ or _preparatory_ tasks, which do not materially influence the decision; never if the system __profiles__ people
- __Limited risk__ $\rightarrow$ _transparency_ obligations ([Art. 50](https://artificialintelligenceact.eu/article/50/)), possibly _on top of_ high-risk ones
    + _if_ the system _interacts_ with people or _generates_ content: chatbots must disclose they are AI; synthetic content must be _marked_; deepfakes must be _labelled_
- __Minimal risk__ $\rightarrow$ no specific obligations
    + _all other cases_: e.g. spam filters, AI in video games
- Orthogonally: __general-purpose AI (GPAI) models__, with obligations for their _providers_ ([Art. 53](https://artificialintelligenceact.eu/article/53/); systemic risk: [Art. 51](https://artificialintelligenceact.eu/article/51/), [Art. 55](https://artificialintelligenceact.eu/article/55/))

{{% /small %}}

{{% /col %}}
{{% col class="col-4" %}}

{{< image src="./ai-act-pyramid.png" max-h="50vh" alt="The AI Act risk pyramid, top to bottom: unacceptable risk (prohibited), high risk (regulated), limited risk (transparency), minimal risk (unregulated)" >}}

{{% /col %}}
{{% /multicol %}}

{{% fragment %}}
> Our __running example is high-risk__: it contributes to deciding _admission_ to a PhD programme. The same LLM, used to summarise news, would be _minimal_ risk: the Act regulates the __use__, not the technology
{{% /fragment %}}

---

## EU AI Act: who must do what?

| Role | Who is it? | Main obligations (for high-risk systems) |
|---|---|---|
| __Provider__ | who _develops_ the system and puts it on the market / into service under its name | risk management (Art. 9), data governance (Art. 10), technical documentation (Art. 11), automatic __logging__ (Art. 12), instructions for use (Art. 13), __human oversight by design__ (Art. 14), accuracy & robustness (Art. 15), quality management, conformity assessment, registration, post-market monitoring |
| __Deployer__ | who _uses_ the system under its authority | use it as instructed; assign __human oversight__ to competent, trained people; ensure input data are relevant; __monitor__ it; keep __logs__ for ≥ 6 months; __inform__ affected people (Art. 26); public bodies: __fundamental rights impact assessment__ (Art. 27) |
| __Affected person__ | e.g. the candidate | right to an __explanation__ of decisions based on high-risk AI output (Art. 86) |

- Beware: a deployer __becomes a provider__ if it _substantially modifies_ a system, or puts its _own name_ on it (Art. 25)
    + e.g. a University building its own admission assistant on top of an LLM API is the _provider_ __and__ the _deployer_ of that system
- These roles are __distinct__ from the GDPR ones (_controller_, _processor_): both sets of responsibilities must be identified
- __GPAI model providers__ (e.g. OpenAI, Mistral) must provide technical documentation to downstream providers, a _copyright policy_, and a public _summary of training data_ (Art. 53); models with _systemic risk_ (presumed above 10<sup>25</sup> FLOPs of training, Art. 51(2)) also need evaluations, adversarial testing, incident reporting (Art. 55)
    + _open-source_ GPAI models are exempted from the documentation duties only, and only if they do not pose systemic risk (Art. 53(2), details [later](#/open-models-ai-act))
    + a voluntary [GPAI Code of Practice](https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai) (July 2025) details how to comply

---

## EU AI Act: timeline, literacy, penalties

### Timeline (as amended by the _Digital Omnibus on AI_, [Reg. (EU) 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng))

| Date | What applies |
|---|---|
| 1 Aug 2024 | entry into force |
| 2 Feb 2025 | prohibitions (Art. 5), AI literacy (Art. 4) |
| 2 Aug 2025 | GPAI model obligations, governance structures |
| 2 Aug 2026 | general application, including transparency (Art. 50) |
| 2 Dec 2026 | new prohibitions (Art. 5(1)(ba)–(bb)): AI generating non-consensual intimate imagery ("nudifiers") or child sexual abuse material; end of the grace period for the Art. 50(2) _marking_ duty, for generative systems already on the market before 2 Aug 2026 |
| __2 Dec 2027__ | high-risk systems of _Annex III_ (e.g. education), postponed from 2 Aug 2026 |
| 2 Aug 2028 | high-risk systems of _Annex I_ (safety components of regulated products), postponed from 2 Aug 2027 |

---

## EU AI Act: literacy, penalties, standards


- __AI literacy__ (Art. 4): providers and deployers must take measures to _support_ the AI literacy of their _staff_ (this course is part of it!)
    + as amended by the Omnibus: previously, they had to _ensure_ a sufficient level of literacy
- __Penalties__ (Art. 99): up to €35M or 7% of worldwide turnover for prohibited practices; up to €15M or 3% for most other violations
- __Transparency__: a [Code of Practice on AI-generated content](https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content) details marking and labelling
- __Standards__: conformity in practice goes through _harmonised standards_ (CEN-CENELEC JTC 21, still being drafted: one reason for the Omnibus delay); AI management systems: [ISO/IEC 42001:2023](https://www.iso.org/standard/42001); outside the EU: [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework) (2023), plus its GenAI profile (NIST AI 600-1, 2024)

---

## National law and institutional policies

### Italy: [Legge 23 settembre 2025, n. 132](https://www.gazzettaufficiale.it/eli/id/2025/09/25/25G00143/sg) (in force since 10 Oct 2025)

- complements the AI Act: [AgID](https://www.agid.gov.it/) and [ACN](https://www.acn.gov.it/) are the national _AI authorities_ (Art. 20)
- _public administration_: AI is only _instrumental_, the human official remains solely _responsible_ for decisions (Art. 14)
- _intellectual professions_: AI only for _supporting_ activities, and clients must be _informed_ (Art. 13)
- _minors_: under 14s need parental consent to use AI (Art. 4)
- _copyright_: only _human_ works are protected (AI-assisted ones are, if they result from the author's intellectual effort); rules on text and data mining (Art. 25)
- new _crime_: unlawful dissemination of AI-generated _deepfakes_ (Art. 26)
- _health_: AI supports, the physician decides (Art. 7); _work_: employers must _inform_ workers about AI use (Art. 11)
- _delegated decrees_ (Art. 24): approved in final reading on 4 Aug 2026; the one on police use and liability is [D.Lgs. 160/2026](https://www.normattiva.it/) (GU 15 Sep 2026), the one on authorities, training, and work was expected in Oct 2026

### University of Bologna: [GenAI policy for teaching and research](https://www.unibo.it/it/allegati/policy-per-un-uso-etico-e-responsabile-dell2019intelligenza-artificiale-generativa-nelle-attivita-di-didattica-e-ricerca/@@download/file/Policy-Generative-AI.pdf)

- GenAI use is _allowed_: principles of human centrality, transparency, accountability, accuracy, respect for rights
- __substantial__ uses (e.g. AI-written papers, theses, or assessed work) must be __declared__; GenAI cannot be an _author_
- __no substantial use__ where it _affects others_: e.g. _peer review_, _evaluating_ research projects, __grading students__
- __no personal data__ of third parties, confidential or unpublished material in online GenAI tools, without a legal basis and guarantees
- a separate [policy for administrative staff](https://www.unibo.it/it/allegati/PolicyUsoAI_Amministrazione.pdf) exists

{{% fragment %}}
> For the running example: scores must remain _suggestions_ to the committee, candidates' data must not go to consumer chatbots, and the University is accountable for the whole process. Whether even _suggested_ scores count as a "substantial use" in evaluating others is __not__ settled by the policy's wording: the pilot needs an explicit approval (e.g. by the DPO and the relevant academic bodies)
{{% /fragment %}}

{{% /section %}}

---

# Open models, licensing, and "sovereignty"

---

{{% section %}}

{{< slide id="open-models" >}}

## What makes a model _"open"_? The general concept

A model release is a __bundle__ of separately _openable_ artifacts: downloading one of them (usually the weights) says little about the others

| Component | What a useful release contains | What it enables |
|---|---|---|
| __Weights__ | final parameters (ideally also intermediate checkpoints) | local inference, fine-tuning, independent hosting |
| __Inference code__ | architecture, tokenizer, generation code, configuration | actually _running_ the weights |
| __Training code & recipe__ | data processing, hyper-parameters, training and post-training (SFT, RL) pipelines | understanding _how_ the weights arose; re-training |
| __Training data__ | the actual training mixture, in training-ready form | data auditing, contamination analysis, exact reproduction |
| __Data information__ | provenance, sources, filtering and selection processes | a (weaker) substitute when data cannot be redistributed |
| __Documentation__ | model card, technical report, evaluations, limitations | auditability, downstream risk assessment |
| __Licenses__ | _separate_ licences for weights, code, and data | knowing what you may _legally_ do with all the above |

---

## Openness is _graded_, not binary

{{% small "90%" %}}

{{< image src="./openness-bar.svg" max-h="30vh" alt="Openness of seven release components for a closed API model, an open-weight model (Llama 4) and a fully open model (OLMo 3): downloadable weights do not make a model open" >}}

| Framework | Question it answers |
|---|---|
| [Liesenfeld & Dingemanse, FAccT 2024](https://doi.org/10.1145/3630106.3659005) | how open is a release _in practice_? (14 dimensions, 40 text LLMs + 6 text-to-image models) |
| [European Open Source AI Index](https://osai-index.eu/database/) | which open-science artifacts were actually released? (graded score; top ranks in July 2026: YuLan-Mini, BLOOMZ, OLMo 3, Apertus) |
| [Stanford Foundation Model Transparency Index](https://crfm.stanford.edu/fmti/December-2025/index.html) (Dec. 2025) | how _transparent_ are providers? (mean score 41/100, down 17 from 2024; IBM 95, DeepSeek 32, Alibaba 26: open weights $\neq$ transparency) |
| [OSI Open Source AI Definition](https://opensource.org/ai/open-source-ai-definition) | does a system meet a _normative_ definition of "open source AI"? (next slide) |

- __Open-washing__: presenting a model as "open" or "open source" based on _one_ disclosed component (typically the weights), while the artifacts or legal freedoms needed to study, reproduce, modify, or freely use it are missing
    + e.g. _Llama 4_ (downloadable weights, restrictive licence), _Gemma 3_ (custom terms with use restrictions), _Mistral 3_ (called ["open-source"](https://mistral.ai/news/mistral-3/) by its vendor: Apache 2.0 weights, undisclosed training data)
    + by contrast, OpenAI calls [gpt-oss](https://openai.com/index/introducing-gpt-oss/) "_open-weight_": the more accurate term

{{% /small %}}

---

## The OSI Open Source AI Definition (OSAID 1.0, Oct. 2024)

- Users must be able, _without asking permission_, to:
    1. __use__ the system for _any_ purpose
    2. __study__ how it works
    3. __modify__ it for any purpose
    4. __share__ it, with or without modifications
- This requires the _preferred form for making modifications_:
    + __data information__: enough detail on training data for a skilled person to build a _substantially equivalent_ system
    + __code__: the _complete_ training and inference pipeline
    + __parameters__: weights and configuration, under terms allowing to use, study, modify, and share them
- __Controversy__: OSAID does __not__ require releasing the training data itself (cf. [OSI's FAQ](https://opensource.org/ai/faq))
    + OSI: data may be personal, copyrighted, or confidential, so requiring it would exclude too many systems
    + critics: without the data, exact reproduction and data-level auditing are impossible
- OSI's [initial validation](https://opensource.org/ai/final-board-report) found that _Pythia_, _OLMo_, _Amber_, _CrystalCoder_, and _T5_ passed, while _Llama 2_, _Grok_, _Phi-2_, and _Mixtral_ did not
    + a _snapshot_ of 2024, __not__ a certification registry for later versions

---

## The licensing landscape (as of September 2026)

| Category | Examples | What is open | Main limitation |
|---|---|---|---|
| __Closed__ (API-only) | GPT, Claude, Gemini, Mistral's "Premier" models | API + documentation | no weights; usage governed by _terms of service_ |
| __Open weights, restrictive license__ | [Llama 4](https://www.llama.com/llama4/license/), [Gemma 3](https://ai.google.dev/gemma/terms), [Teuken v0.6](https://huggingface.co/openGPT-X/Teuken-7B-instruct-v0.6), BLOOM ([RAIL](https://huggingface.co/bigscience/bloom-560m/blob/main/LICENSE)) | weights, inference code | use-based, geographic, commercial, or downstream restrictions: _not_ "any purpose" |
| __Open weights, permissive license__ | [Gemma 4](https://ai.google.dev/gemma/docs/core/model_card_4), [Qwen3](https://huggingface.co/Qwen/Qwen3-8B), [DeepSeek-R1](https://huggingface.co/deepseek-ai/DeepSeek-R1), [gpt-oss](https://huggingface.co/openai/gpt-oss-120b), [Mistral Large 3 / Small 4](https://docs.mistral.ai/getting-started/models/) | weights under Apache 2.0 or MIT | training data and full pipeline _not_ released |
| __Fully (or nearly) open__ | [OLMo 3](https://allenai.org/blog/olmo3), [Apertus](https://www.apertus-ai.org/), [Minerva](https://huggingface.co/sapienzanlp/Minerva-7B-base-v1.0) | weights + code + data (or data pipeline) + docs | reproduction still needs _enormous_ compute |

---

## The licensing landscape (as of September 2026)

### Licences change across versions: always check the __exact checkpoint__

| Model | Before | Now |
|---|---|---|
| __Gemma__ | Gemma 3: custom Gemma Terms, with cascading use restrictions | Gemma 4 (2026): __Apache 2.0__ |
| __DeepSeek-V3__ | original V3: custom DeepSeek Model Agreement | V3-0324: [relicensed under __MIT__](https://api-docs.deepseek.com/news/news250325) (March 2025) |
| __Mistral__ | historically mixed | _still_ mixed: Large 3 and Small 4 Apache 2.0, Medium 3.5 "Modified MIT", several models proprietary |
| __Teuken__ | v0.4-commercial: Apache 2.0 | v0.6: __non-commercial__ ("newer" does not mean "more permissive") |
| __iGenius → Domyn__ | Italia 9B: MIT; Italia 10B: [custom, non-open licence](https://secure.igenius.ai/legal/iGenius%2BLicense%2BItalia%2B10B.pdf) | [rebranded Domyn](https://www.domyn.com/news/introducing-domyn) (June 2025); [Domyn Small 10B](https://www.domyn.com/news/introducing-domyn-small-an-open-european-reasoning-llm-built-for-ai-ownership) (May 2026): MIT |

---

## What do restrictive licences mean in practice?

| Licence | On-premises use | Fine-tuning | Hosted service | Redistribution |
|---|---|---|---|---|
| __Llama 4__ ([licence](https://github.com/meta-llama/llama-models/blob/main/models/llama4/LICENSE), [AUP](https://github.com/meta-llama/llama-models/blob/main/models/llama4/USE_POLICY.md)) | yes, __except__ multimodal models for individuals/companies _based in the EU_ | yes | yes (EU _end users_ of products are carved out) | _"Built with Llama"_ attribution; derived models named _"Llama..."_; separate licence above 700M monthly active users |
| __Gemma 3__ ([terms](https://ai.google.dev/gemma/terms)) | yes, within the prohibited-use policy | yes, derivatives inherit the restrictions | counts as _distribution_ | restrictions must be passed to downstream users; Google may restrict use _"remotely or otherwise"_ (a contractual right, not a kill switch) |
| __OpenRAIL__ ([OpenRAIL-M](https://www.licenses.ai/blog/2022/8/26/bigscience-open-rail-m-license)) | yes, for permitted purposes | yes, for permitted purposes | yes, users bound to use restrictions | use restrictions must be passed on |
| __Apache 2.0 / MIT__ | yes | yes | yes | yes, with attribution/notices (and patent clauses, for Apache) |

{{% fragment %}}
> __Running example__: the admission assistant must read _passport pictures_, hence needs a __multimodal__ model. The University of Bologna is an EU organisation: under Llama 4's acceptable use policy, it is __not__ granted the right to use Llama 4's multimodal models. vision-capable Gemma 4, [Qwen3-VL](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct), or Mistral Small 4 (all Apache 2.0) raise no such issue
{{% /fragment %}}

---

## Derivatives: fine-tunes, distillation, merges, data, outputs

- __Fine-tunes__ remain subject to the base model's licence: easy for Apache/MIT, restrictions _propagate_ for Gemma 3 and Llama
- __Distillation__ is license-specific:
    + Gemma 3 counts models trained on Gemma's _outputs_ (synthetic data) as _Model Derivatives_
    + DeepSeek-R1 (MIT) allows distillation, but its published _distills_ are fine-tunes of other models, and __inherit their licenses__ ([Qwen](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-32B) → Apache 2.0, [Llama](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Llama-70B) → Llama licence)
- __Merges__: a merge of models A and B must (conservatively) satisfy __both__ licences; a restrictive component is not "washed away"
    + whether weights are copyrightable at all is still legally _unsettled_
- __Training data__ has its _own_ licence: e.g. OLMo 3 is Apache 2.0, but its dataset [Dolma 3](https://huggingface.co/datasets/allenai/dolma3_mix-6T) is ODC-By (attribution required), and its sources may carry further terms
- __Outputs__: "the vendor claims no rights on outputs" $\neq$ "outputs are free of restrictions"
    + e.g. using Llama _outputs_ to train a distributed model triggers Llama's _naming_ requirement
    + proprietary vendors offer _copyright indemnities_ for outputs (e.g. Microsoft's Copilot Copyright Commitment, Google's generative AI indemnification, OpenAI's Copyright Shield, Anthropic's commercial terms), usually for paid or enterprise tiers only, and with conditions; open-weight licences give none
    + in Italy, only _human_ works are protected (L. 132/2025, Art. 25: cf. [above](#/regulation))

---

{{< slide id="open-models-ai-act" >}}

## Open models under the EU AI Act

| GPAI provider duty ([Art. 53](https://artificialintelligenceact.eu/article/53/)) | Ordinary GPAI | Free/open-source GPAI, _without_ systemic risk |
|---|---|---|
| (a) technical documentation (for the AI Office) | required | __exempt__ |
| (b) information for downstream providers | required | __exempt__ |
| (c) policy to comply with EU _copyright_ law (incl. text-and-data-mining opt-outs) | required | __still required__ |
| (d) public _summary of training content_ (AI Office template) | required | __still required__ |
| systemic-risk obligations ([Art. 55](https://artificialintelligenceact.eu/article/55/)) | if > 10<sup>25</sup> FLOPs (presumption of [Art. 51(2)](https://artificialintelligenceact.eu/article/51/)) | __no exemption__: an open model _with_ systemic risk keeps __all__ duties, (a) and (b) included |

- To qualify, the model must be released under a licence allowing _access, use, modification, and distribution_, with weights, architecture, and usage information _public_
    + this is much __weaker__ than OSAID: no training data or training code needed
- Non-EU providers of open-source GPAI are also exempted from appointing an EU _authorized representative_ ([Art. 54(6)](https://artificialintelligenceact.eu/article/54/)), unless the model poses systemic risk
- cf. the Commission's [AI Act Service Desk FAQ](https://ai-act-service-desk.ec.europa.eu/en/ai-act/faq/how-does-ai-act-apply-general-purpose-ai-models-released-open-source) on open-source GPAI models

> The AI Act gives open-source GPAI a __documentation discount__: __not__ a copyright exemption, __not__ a training-data-summary exemption, and __not__ a systemic-risk exemption

---

{{< slide id="sovereignty" >}}

## "Sovereign AI": a framing, and its limits

- Several European and Italian actors frame open, locally-developed models as a matter of __digital sovereignty__
    + reduce dependency on US and Chinese providers; better support for EU _languages_; compliance with EU _law_
- The framing mixes (at least) three __distinct__ goals, which should _not_ be conflated:
    1. __where__ a model is _developed_ (nationality of the developer)
    2. __where__ it is _executed_, and data are processed (_operational_ control)
    3. whether its making can be _inspected_ and _reproduced_ (_auditability_)
- Goals 2 and 3 do __not__ require goal 1:
    + _any_ open-weight model (e.g. Qwen3, gpt-oss, OLMo 3) can run in an EU data centre
    + the most reproducible models are not necessarily European (e.g. OLMo 3, from the US), and a European vendor may disclose little (e.g. Mistral)

{{% fragment %}}
> Skeptical reading: for an engineer, _where the model runs_ and _what its licence allows_ matter much more than _who trained it_. The evidence (next slides) suggests that EU and Italian models are mostly __small__, __late__, and __not competitive__ with the frontier, nor with the best global open-weight models
{{% /fragment %}}

---

{{< slide id="gap-at-a-glance" >}}

## The gap, at a glance

{{< image src="./gap-in-numbers.svg" max-h="48vh" alt="Stanford AI Index 2026, 2025 figures. Private AI investment: United States 285.9 billion dollars, Europe 20.9, China 12.4, Italy less than 1. Notable AI models: United States 59, China 35, Europe 1 in France (plus 1 in the United Kingdom), Italy none listed" >}}

> The United States invest in AI __more than ten times__ as much as Europe; Italy is not among the top 15 countries (details in the next slide)

---

## The gap, in numbers

Data from the [Stanford AI Index 2026](https://hai.stanford.edu/ai-index/2026-ai-index-report) (2025 figures):

| | United States | China | Europe | Italy |
|---|---|---|---|---|
| _Notable_ AI models released (Epoch AI, Fig. 1.1.13) | __59__ | 35 | 1 (France); 1 more in the UK | none listed |
| Private AI investment (Quid, Fig. 4.2.8, 4.2.11) | __\\$285.9B__ | \\$12.4B | \\$20.9B (France \\$4.4B, Germany \\$3.9B) | < \\$1B (not in the top 15) |
| ... of which _generative_ AI (Fig. 4.2.10) | __\\$163.6B__ | \\$1.5B | \\$3.2B | — |
| Newly funded AI companies (Fig. 4.2.9) | __1,953__ | 161 | e.g. Germany 92, France 84 | 38 |
| Growth of private AI investment, 2024 $\rightarrow$ 2025 (Fig. 4.2.11) | +160% | +32% | +7% | — |

- The gap is not closing: it is _widening_, at least for private investment
- Caveats: private investment understates _state_ funding (notably China's, and EU/national programmes such as EuroHPC AI Factories); counts by affiliation may double-count multinational teams

---

## Italian initiatives

| Model | Who | What | Licence | Status (Sep. 2026) |
|---|---|---|---|---|
| [Minerva](https://huggingface.co/sapienzanlp/Minerva-7B-base-v1.0) | Sapienza NLP, within the [FAIR](https://fondazione-fair.it/) PNRR project; trained on CINECA's Leonardo | 350M, 1B, 3B, and __7B__, from scratch; 1.14T Italian + 1.14T English + 200B code tokens | Apache 2.0, open data | 7B presented in Nov. 2024; still the flagship, research-grade |
| [LLaMAntino / ANITA](https://huggingface.co/swap-uniba/LLaMAntino-3-ANITA-8B-Inst-DPO-ITA) | Univ. of Bari | _fine-tunes_ of Llama, Mistral, gpt-oss for Italian (not trained from scratch) | inherited; [ANITA-NEXT](https://huggingface.co/m-polignano/ANITA-NEXT-24B-Magistral-2506-ITA)'s metadata says Apache 2.0, its card says "research only" | active research project; licence hygiene is weak |
| [Velvet](https://huggingface.co/Almawave/Velvet-14B) | Almawave (private); trained on Leonardo | 2B and 14B, 6 languages (~23% Italian for the 14B) | Apache 2.0 | released Jan.–Feb. 2025, static since |
| [Italia](https://huggingface.co/sapienzanlp/modello-italia-9b) → [Domyn Small](https://huggingface.co/domyn/Domyn-Small-v1.0) | iGenius (private), renamed Domyn in June 2025 | Italia 9B (2024), then 10B; Domyn Small 10B (May 2026), 50+ languages | Italia 9B: MIT; Italia 10B: _custom, non-open_; Domyn Small: MIT | company focus moved to _proprietary_ large models |

- A "__national__" model says nothing about its _openness_: compare Minerva (Apache, open data) with Italia 10B (restrictive licence)
- Italian models trained _from scratch_ range from 0.35B (Minerva) to 14B (Velvet); larger ones (e.g. ANITA-NEXT 24B) are _fine-tunes_ of foreign models: one or two orders of magnitude below the frontier

---

## European initiatives

| Initiative | Who | What | Licence | Status (Sep. 2026) |
|---|---|---|---|---|
| [EuroLLM](https://huggingface.co/utter-project/EuroLLM-22B-2512) | IST Lisbon, Univ. of Edinburgh, Unbabel, et al.; EuroHPC and Horizon Europe funding | 1.7B, 9B, 22B; 35 languages (all 24 EU ones), ~4T tokens | Apache 2.0 | 22B released Feb. 2026 |
| [OpenEuroLLM](https://openeurollm.eu/) | 20 members, led by Charles University and AMD Silo AI; Digital Europe grant (Feb. 2025, 3 years) | "truly open" models for all EU languages | open (planned) | so far only small _reference_ models (e.g. [38 monolingual 2.15B](https://openeurollm.eu/blog/hplt-oellm-38-reference-models), with HPLT); flagship still pending |
| [OpenLLM-France](https://openllm-france.fr/en/main-page-en/) | French consortium, Bpifrance funding | [Lucie-7B](https://huggingface.co/OpenLLM-France/Lucie-7B), then [Luciole](https://huggingface.co/collections/OpenLLM-France/luciole-llm) 1B/8B/23B (~30% French) | open data, weights, code | research project |
| [Teuken / OpenGPT-X](https://www.iais.fraunhofer.de/en/industries_and_cross-sector_solutions/cross-sector_solutions/generative-ai/opengpt-x.html) | Fraunhofer, FZ Jülich, et al.; ~€14M from the German government | 7B, 24 EU languages | v0.4: Apache 2.0; v0.6: non-commercial | project __ended__ in March 2025; models still downloadable |
| [Apertus](https://www.apertus-ai.org/) | ETH Zurich, EPFL, CSCS (Swiss AI Initiative: CHF 20M + 10M GPU-hours) | 8B, 70B; 1.5 (July 2026) adds images, reasoning, tools | Apache 2.0, fully open | the most complete open release in Europe; 2.0 planned for 2027 |
| [Mistral AI](https://docs.mistral.ai/getting-started/models/) | French private company | from small to large MoE models | mixed: Apache 2.0, Modified MIT, proprietary | the European vendor closest to the frontier; little training disclosure |

---

## Infrastructure and policy

- __EuroHPC AI Factories__: supercomputing centres opened to AI training and use
    + [IT4LIA](https://www.hpc.cineca.it/projects/it4lia/), at CINECA in Bologna (with Austria and Slovenia), was among the [first seven](https://eurohpc-ju.europa.eu/selection-first-seven-ai-factories-drive-europes-leadership-ai-2024-12-10_en) selected in Dec. 2024 (€1.5bn in total, EU + national funds)
    + beware: IT4LIA is an AI __Factory__, __not__ an AI _Gigafactory_: the [Gigafactories call](https://www.eurohpc-ju.europa.eu/eurohpc-joint-undertaking-launches-ai-gigafactories-call-2026-07-30_en) (for frontier-scale training) opened only in July 2026, with a Nov. 2026 deadline
- __Data__: [ALT-EDIC](https://www.alt-edic.eu/)'s [LLMs4EU](https://www.alt-edic.eu/projects/llms4eu/) (March 2025, 3 years, 20+ countries) collects language resources for all EU languages, and targets sector-specific models
- __Italian policy__: the [Italian AI Strategy 2024–2026](https://www.agid.gov.it/sites/agid/files/2024-07/Strategia_italiana_per_l_Intelligenza_artificiale_2024-2026.pdf) and [Law 132/2025](#/regulation) call for technology "tailored to the Italian context" and open research artifacts

{{< image src="./europe-timeline.svg" max-h="35vh" alt="Timeline 2023-2026 contrasting global frontier model releases with EU and Italian releases and projects, which are smaller and arrive later" >}}

---

## How good are Italian models?

- Measuring it is hard: translated English benchmarks are _not_ enough
    + [ITA-Bench](https://aclanthology.org/2024.clicit-1.67/) (CLiC-it 2024) mixes translated tasks with native Italian datasets
    + [Evalita-LLM](https://arxiv.org/abs/2502.02289) (2025) uses _native_ Italian tasks, and multiple prompts per task, since rankings are _sensitive_ to prompt wording ([leaderboard](https://huggingface.co/spaces/evalitahf/evalita_llm_leaderboard))
- Published numbers show that small Italian models can be _useful_, e.g. [Velvet-2B](https://huggingface.co/Almawave/Velvet-2B) reports 39.6 on Italian MMLU and 61.9–86.6 on ITA-Bench tasks...
- ... but there is __no robust evidence__ that Italian models outperform large multilingual open models (e.g. Qwen3, Gemma 4), let alone frontier ones, _even on Italian_

{{% fragment %}}
> Leaderboard positions change every few months: when citing a rank, always write the __snapshot date__
{{% /fragment %}}

---

## Recurring issues of European open models

1. __Data__: too little high-quality text in less-resourced languages (the very reason for LLMs4EU and for synthetic data)
2. __Compute__: every project depends on a public supercomputer allocation (Leonardo, MareNostrum 5, JUWELS, Alps); an "open" model is not _reproducible_ by anyone who lacks one
3. __Scale and timing__: _publicly funded_ models trained from scratch mostly 7–23B parameters (Apertus 70B being the exception; Italian ones up to 14B), released _months to years_ after comparable global open models; flagships "planned" or "pending"
4. __Maintenance__: projects have _finite_ funding (e.g. OpenGPT-X ended in 2025): who fixes, updates, and re-evaluates the models afterwards?
5. __Adoption__: public-administration use is mostly _aspirational_ in the sources, not a demonstrated large-scale deployment

{{% fragment %}}
> These initiatives are valuable for __research__, __openness__, and __language coverage__; _research_ releases are (still) __not__ a production-grade alternative to global models, while _commercial_ offers (e.g. Mistral) must be assessed per checkpoint and workload, like any other. An EU organisation can get operational control by running a _global_ open-weight model on _EU_ infrastructure
{{% /fragment %}}

---

{{< slide id="open-models-checklist" >}}

## Engineering take-aways: pre-adoption checklist

The compliance unit is __checkpoint + licence version + code licences + data licences + deployment + intended use__, not a brand name

| Question | What to check |
|---|---|
| exactly _which_ artifact? | repository, checkpoint hash, release date, licence version |
| commercial use? | Apache/MIT: yes; CC-BY-NC: no; custom licences: read the use restrictions |
| on-premises use? | the licence, not the availability of files (e.g. Llama 4 multimodal in the EU) |
| fine-tuning, distillation, merging? | whether derivatives inherit restrictions; licence of _each_ parent model |
| hosted service or redistribution? | whether serving an API counts as distribution (it does for Gemma 3); attribution and naming duties |
| geography or scale limits? | e.g. Llama 4: EU multimodal clause, 700M monthly users |
| training and fine-tuning data? | provenance, licences (e.g. ODC-By), personal data |
| AI Act role? | are _we_ becoming a GPAI provider (e.g. by fine-tuning and distributing)? does the open-source exemption apply? |
| reproducibility needed? | self-hosting: permissive weights suffice; audit or research: prefer fully open models (OLMo 3, Apertus) |

> Mnemonic: __weights → licence → recipe → data → regulatory role__: a model is only as open as the layer that matters for your use

---

## Engineering take-aways: three scenarios

{{% multicol %}}
{{% col %}}

### A UniBo lab, on-premises

- wants: local RAG/chat, fine-tuning on university material, reproducible experiments
- good fits: OLMo 3, Apertus (reproducibility); Gemma 4, Qwen3, gpt-oss, Mistral Apache models (weights only suffice); Minerva (Italian-centric research)
- ruled out: Llama 4 _multimodal_ (EU clause)

{{% /col %}}
{{% col %}}

### An Italian startup reselling a fine-tune

- wants: fine-tune, host, sell the model
- good fits: Apache/MIT weights (Gemma 4, Qwen3, gpt-oss, DeepSeek-R1, Mistral Large 3, OLMo 3, Domyn Small)
- beware: R1 _distills_ (Llama-based ones inherit Llama's licence); Gemma 3 (restrictions flow to customers); Teuken v0.6 (non-commercial)

{{% /col %}}
{{% col %}}

### A public administration

- wants: EU-controlled deployment and auditability
- _auditability_: Apertus, OLMo 3, Minerva
- _operational control_: any permissively licensed model on EU infrastructure (incl. Mistral, EuroLLM, Velvet, Domyn Small)
- beware: IT4LIA/CINECA provides _compute_, not a model licence

{{% /col %}}
{{% /multicol %}}

{{% /section %}}

---

# Agentic Technique Selection Criteria

---

{{% section %}}

{{< slide id="technique-selection" >}}

## Which technique? Recall

- Recall the [technique selection](../rag/#/technique-selection) from the RAG lecture: prompting, tools and agents, RAG, skills and workflows, fine-tuning
    + each option adds _effort_ to the previous ones, and _complexity_ to the system
    + choose by asking _what is missing_ (knowledge, actions, a reliable procedure, a style), cf. the [intuitive example](../rag/#/technique-selection-example)
- From the governance viewpoint, what matters are the __trade-offs__ (next slide): _cost_, _control_, _compliance_, and _time-to-market_

---

{{< slide id="which-technique" >}}

## Which technique? Trade-offs

{{% small "80%" %}}

| Technique | Quality | Cost | Control | Compliance | Time-to-market |
|---|---|---|---|---|---|
| __Prompting__ | good, if the model knows enough | low (but long prompts cost tokens at each request) | high: prompts are versioned text | easy to audit | fastest |
| __Tools / agents__ | high for tasks needing actions or live data | medium (more requests per task) | medium: behaviour is less predictable | needs _least privilege_ and logging | medium |
| __RAG__ | high for knowledge-intensive tasks | medium (indexing + longer prompts) | high: knowledge base is inspectable and updatable | data stays in _your_ store; access control needed | medium |
| [__Skills__](../skills/#/skills-vs-others) | high, if the agent picks the right skill | low–medium | medium: the agent decides when to apply them | depends on the tools the skill allows | fast (write a document) |
| __Workflows__ | high and _consistent_ | medium | highest: steps are fixed by the engineer | easy to audit step by step | slow (more code) |
| __Fine-tuning__ | highest for _narrow_ tasks, if data suffice | high (data, training, re-training at each model update) | low–medium: behaviour baked into weights | training data must be lawful; licence must allow it | slowest |

{{% /small %}}

- These options __combine__: e.g. a workflow whose steps use prompting, RAG, and tools
- Empirically, RAG tends to outperform fine-tuning at injecting _new knowledge_ ([Ovadia et al., 2023](https://arxiv.org/abs/2312.05934)), while fine-tuning is better at shaping _form_

> Recall the [rule of thumb](../rag/#/technique-selection): start with prompting, measure, and add complexity only when evaluations show that it is _needed_

{{% /section %}}

---

# Model Selection Criteria

---

{{% section %}}

{{< slide id="model-selection" >}}

## Which model? The general concept

- Choosing a model is a _governance_ decision, since it affects all five dimensions at once:
    + _quality_ (capabilities), _cost_ (price per token, or hardware), _control_ (open weights? version pinning? deprecation?), _compliance_ (licence, provider's jurisdiction and data policies), _time-to-market_ (availability, ecosystem)
- It requires _information_ about models, which comes from:
    1. their __documentation__ (model cards, system cards, licences, terms of service)
    2. public __evaluations__ (benchmarks, leaderboards)
    3. __your own__ evaluations on the task at hand
- It is __not__ a one-off decision: models are _updated_, _deprecated_, and _surpassed_ every few months, so the choice must be _re-assessed_ periodically (and made _reproducible_)

(cf. [model zoos](../llmaas/#/model-zoos) in the LLM-as-a-Service lecture)

---

## Model documentation: model cards, system cards, datasheets

- __Model cards__: recall them from the [model zoos](../llmaas/#/model-zoos) of the LLM-as-a-Service lecture ([Mitchell et al., 2019](https://arxiv.org/abs/1810.03993); [Hugging Face's guide](https://huggingface.co/docs/hub/model-cards)); here, what matters is what they say about _governance_ (below)
- __Datasheets for datasets__ ([Gebru et al., 2021](https://arxiv.org/abs/1803.09010)): the same idea, for training data (motivation, composition, collection, recommended uses)
- __System cards__: longer reports published by frontier providers for each model release, focusing on _safety_ evaluations, red-teaming, and mitigations
    + e.g. [OpenAI's](https://openai.com/index/gpt-oss-model-card/) and [Anthropic's](https://www.anthropic.com/system-cards) system cards

{{< image src="./model-card-anatomy.svg" max-h="35vh" alt="Anatomy of a model card: eight sections, from model details to licence, each tagged with the governance dimensions it informs (quality, compliance, control)" >}}

- __What to look for__, as an engineer: _license_, _languages_, _context window_, _knowledge cut-off_, _intended uses_ (does yours fit?), known _limitations_, and _evaluations_ relevant to your task

---

## Measuring _general_ capabilities: frontier benchmarks

As models _saturate_ classic benchmarks, new ones try to measure what models __cannot__ (yet) do:

{{% multicol %}}
{{% col class="col-8" %}}
{{% small "90%" %}}
- __ARC-AGI__ ([Chollet, 2019](https://arxiv.org/abs/1911.01547)): intelligence as _skill-acquisition efficiency_, measured on visual puzzles that are easy for humans, and require _abstracting_ rules from a few examples
    + [ARC-AGI-2](https://arxiv.org/abs/2505.11831) (2025) raised the difficulty; the [ARC Prize 2025](https://arcprize.org/blog/arc-prize-2025-results-analysis) grand prize went _unclaimed_
    + [ARC-AGI-3](https://arcprize.org/blog/arc-agi-3-launch) (March 2026) is _interactive_, i.e. an [agentic benchmark](#/agentic-benchmarks): cf. the [leaderboard](#/arc-agi-3-leaderboard) below
- __Humanity's Last Exam__ ([Phan et al., 2025](https://arxiv.org/abs/2501.14249)): 2,500 expert-written questions across disciplines, designed to be _un-googleable_
    + best models went from single digits (early 2025) to ~60% (cf. [Artificial Analysis](https://artificialanalysis.ai/evaluations/humanitys-last-exam), September 2026)
- __METR's time horizon__ ([Kwa et al., 2025](https://arxiv.org/abs/2503.14499)): the _length_ of tasks (in human-expert time) that an agent completes with 50% success
    + _doubling_ every ~7 months over 2019–2025 (212 days, in the original paper), and faster since 2023: ~4 months (129 days, METR's Time Horizon 1.1 fit, cf. [live measurements](https://metr.org/time-horizons))
- __Aggregated views__: the [Stanford AI Index 2026](https://hai.stanford.edu/ai-index/2026-ai-index-report) describes a _jagged frontier_: models winning maths olympiad gold medals, yet failing at reading analog clocks
{{% /small %}}
{{% /col %}}
{{% col class="col-4" %}}
{{< image src="./benchmark-saturation.png" max-h="48vh" alt="AI Index 2026, Figure 2.1.1: best model performance relative to the human baseline, 2012-2025, on ImageNet, SuperGLUE, MMLU, GPQA Diamond, MATH, MMMU, AIME, SWE-bench Verified, OSWorld and others: each benchmark climbs towards or past the human baseline, newer ones ever faster" >}}

<small>Source: [Stanford AI Index 2026](https://hai.stanford.edu/ai-index/2026-ai-index-report), ch. 2, Figure 2.1.1 ([CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/))</small>
{{% /col %}}
{{% /multicol %}}

> __Engineering take-away__: frontier benchmarks tell you where the _state of the art_ is, not whether a model is good for __your__ task

---

## Frontier benchmarks: METR's time horizons

{{< image src="./task-completion-time-horizon.png" max-h="50vh" alt="METR: length of software tasks (in human time) that LLMs complete 50% of the time, by release date, log scale: from seconds (GPT-2, 2019) to about 1 hour (o1, late 2024), several hours (Claude Opus 4.6, early 2026), and about 16 hours (Claude Mythos Preview, early, April 2026), along an exponential trend; measurements above 16 hours are unreliable with the current task suite" >}}

- E.g. the 50% time horizon of Claude Mythos Preview (April 2026) is ~17 hours, at the limit of what METR's task suite can measure
- Caveats: _software_ tasks only, 50% success (the 80% horizon is much shorter), wide confidence intervals

<small>Source: [METR, time horizons](https://metr.org/time-horizons), retrieved October 2026</small>

---

## Frontier benchmarks: METR's time horizons (cont.)

{{% multicol %}}
{{% col %}}
{{< image src="./tasks-length-completed-by-agents.png" max-h="45vh" alt="Original METR chart (Kwa et al., 2025): length of tasks AI agents complete autonomously with 50% success, 2019-2025, on 169 software engineering, cybersecurity, reasoning and ML tasks; an exponential fit (doubling time 212 days, R² 0.98) beats linear and hyperbolic fits" >}}

- The original fit: doubling every __212 days__ (2019–2025)
{{% /col %}}
{{% col %}}
{{< image src="./methodological-details.png" max-h="45vh" alt="METR's method for Claude Mythos Preview (early): each task of the Time Horizon 1.1 suite plotted by human time-to-complete and estimated success rate; a logistic fit crosses 50% at about 17 hours; measurements above 16 hours are unreliable with the current task suite" >}}

- How a horizon is computed: success rate vs. human task length, then a _logistic_ fit, read at 50%
{{% /col %}}
{{% /multicol %}}

<small>Source: [METR, time horizons](https://metr.org/time-horizons), retrieved October 2026</small>

---

{{< slide id="arc-agi-3-leaderboard" >}}

## Frontier benchmarks: the ARC-AGI-3 leaderboard

{{< image src="./arc-agi-3-leaderboard.png" max-h="50vh" alt="ARC-AGI-3 verified leaderboard, score versus cost per run (log scale): the best models with the standard harness reach about 63% (GPT-6 Astra, Max) at tens of thousands of dollars; Claude Opus 5 (High) about 30%; with the Provider Adapter harness, GPT-6 Astra and GPT-6.1 Sol reach 90–100%; most other models stay below 10%" >}}

- From < 1% at launch (March 2026) to 62.7% with the _standard_ harness (the software driving the agent), and ~99% with a _general-purpose_ harness (keeping reasoning state, compacting the conversation), in 6 months
    + at a cost of thousands to tens of thousands of dollars per full run; humans solve all environments

<small>Source: [ARC Prize leaderboard](https://arcprize.org/leaderboard), retrieved October 2026</small>

---

{{< slide id="agentic-benchmarks" >}}

## Agentic benchmarks: how good are [agents](../agents/), in general?

{{% small "90%" %}}

{{% small "80%" %}}

| Benchmark | What the agent must do | At release |
|---|---|---|
| [GAIA](https://arxiv.org/abs/2311.12983) (2023) | answer real-world questions, combining Web search, files, and tools | humans 92%, GPT-4 with plugins 15% |
| [WebArena](https://arxiv.org/abs/2307.13854) (2023) | complete tasks on realistic (self-hosted) Web sites, keeping track of the task state | humans 78%, best GPT-4 agent 14% |
| [AgentBench](https://arxiv.org/abs/2308.03688) (2023) | pursue goals in 8 environments (OS, databases, games, Web, ...) over many turns | large gap between commercial and open models |
| [SWE-bench](https://www.swebench.com/) (2023) | fix _real_ GitHub issues, i.e. build a working model of a code base | a few % (now much higher, cf. coding agents) |
| [$\tau$-bench](https://arxiv.org/abs/2406.12045) (2024) | serve simulated users via tools, following domain _policies_ | pass$^8$ < 25% in retail |
| [ARC-AGI-3](https://arcprize.org/arc-agi/3) (2026) | explore _novel_ interactive environments, infer goals and dynamics, plan | humans 100%, frontier AI < 1% ([March 2026](https://arxiv.org/abs/2603.24621)); best verified in Oct 2026: 62.7% ([leaderboard](https://arcprize.org/leaderboard)) |

{{% /small %}}

- __Representation__ is the bottleneck: agents fail when they cannot _build_, _maintain_, _verify_, and _revise_ the right representation of the task (its state, goals, rules, and the effects of actions)
    + e.g. on a variant of the ARC-AGI-3 environment TR87, Claude Opus 4.6 scores 0% with no harness and 97.1% within a _hand-crafted_ harness, yet 0% under both on BP35 ([ARC-AGI-3 report](https://arxiv.org/abs/2603.24621), §4): a hand-crafted harness can make or break a task, but does not _generalise_
    + whereas a _general-purpose_ harness (keeping reasoning state, compacting the conversation) lifts GPT-6 Astra from 54.8% to 99.9% on the whole benchmark ([leaderboard](https://arcprize.org/leaderboard), Oct 2026): the surrounding software matters as much as the model
- __Success__ without governance is not trustworthy _agency_: success rates say nothing about _how_ the goal was reached (policies, side effects, costs)
- Benchmarks _saturate_ and leak into training data: they help _choosing_ models, but __your own__ evaluations (cf. [evaluating agents](../agents/#/evaluating-agents)) are what tells whether _your_ agent works

{{% /small %}}

---

## How to choose a model for a given task?

{{% multicol %}}
{{% col %}}

### Hard constraints (filter)

1. __Deployment__: on-premises (hardware available?) or on-cloud (budget available?)
2. __Data protection__: can the data leave your premises? which jurisdiction applies to their processing? (cf. GDPR)
3. __License__: is the intended use (e.g. commercial) permitted?
4. __Modalities__: text only? images? audio?
5. __Capabilities__: tool calling? structured output? reasoning?
6. __Context window__: will prompts + documents + history fit?
7. __Languages__: e.g. is Italian supported well enough?

{{% /col %}}
{{% col %}}

### Soft criteria (rank)

- _quality_ on __your__ task (see next slide)
- _latency_ (time to first token, tokens per second)
- _cost_ per request (tokens × price, or hardware amortisation)
- _stability_ of the offer (will the model be deprecated soon?)
- _ecosystem_ (client libraries, documentation, community)

{{% fragment %}}
> __Rule of thumb__: start from the _smallest/cheapest_ model satisfying the hard constraints, measure its quality on your task, and move to _bigger_ models only if needed
{{% /fragment %}}

{{% /col %}}
{{% /multicol %}}

{{< mermaid >}}
%%{init: {'flowchart': {'htmlLabels': false}}}%%
flowchart LR
    Z[("All models
    in the zoo")] --> D[/"Deployment &
    data protection"\] --> L[/"Licence"\] --> C[/"Modalities &
    capabilities"\] --> X[/"Context window
    & language"\] --> S["Shortlist
    (3-5 models)"] --> E["Evaluate on
    your own test set"] --> P(["Pick the cheapest one
    above the quality threshold"])
{{< /mermaid >}}

---

## How to evaluate models?

### 1. Public __benchmarks__ and __leaderboards__ (generic, cheap to consult)

- _benchmarks_: fixed datasets + metrics for some capability
    + e.g. knowledge ([MMLU](https://arxiv.org/abs/2009.03300)), expert reasoning ([GPQA](https://arxiv.org/abs/2311.12022)), coding ([SWE-bench](https://www.swebench.com/)), tool use, long context...
    + holistic frameworks like [HELM](https://arxiv.org/abs/2211.09110) evaluate many models on many scenarios and metrics (not just accuracy)
- _leaderboards_: rankings aggregating benchmark results or human preferences
    + e.g. [Arena](https://arena.ai/) (formerly Chatbot Arena / LMArena: humans blindly compare pairs of answers, cf. [Chiang et al., 2024](https://arxiv.org/abs/2403.04132); but see also the critique by [Singh et al., 2025](https://arxiv.org/abs/2504.20879)), [Artificial Analysis](https://artificialanalysis.ai/) (quality vs. price vs. speed)
- __caveats__:
    + _data contamination_: benchmark items may have leaked into training data (cf. [Xu et al., 2024](https://arxiv.org/abs/2406.04244))
    + _saturation_: top models all score near 100%, so benchmarks stop discriminating (e.g. Hugging Face [retired](https://huggingface.co/spaces/open-llm-leaderboard/open_llm_leaderboard/discussions/1135) its Open LLM Leaderboard in 2025)
    + _Goodhart's law_: once a benchmark becomes a target, it stops being a good measure
    + benchmarks measure _generic_ skills, possibly _not_ the ones your task requires

### 2. __Task-specific__ evaluation (the one that really matters)

- run each shortlisted model on _your_ test dataset, with _your_ scorers, as in the [validating lecture](../validating/#/validation) (deterministic scorers first, [LLM-as-a-Judge](../validating/#/llm-as-a-judge) where code can't help)
- measure _latency_ (wall-clock time, by yourself) and _cost_ too (token counts are in the responses' `usage`; multiply them by the provider's prices, unless the provider reports the cost directly, as Open Router does)

---

{{< slide id="compare-models" >}}

## Exercise 1: Comparing Models on the Running Example (pt. 1)

> __Goal__: the admission committee wants to pick the model to be used for letter scoring (cf. [Example 1 of the Prompt Engineering lecture](../prompting/#/letter-scoring)), based on _evidence_ rather than on hype

> __Code__: put your solution in [`snippets/lecture_governance/exercise1/`](../lab-snippets/snippets/lecture_governance/exercise1/__init__.py) of [`lab-snippets`](../#/lab-snippets-exercises), and run it via `poetry run python -m snippets -l governance -x 1`

### TO-DO List

1. __Shortlist__ 3 models, e.g.:
    + one small _free_ model on Open Router,
    + one larger (possibly free) model on Open Router,
    + one _local_ model via Ollama (if your hardware allows it)
2. Run the letter-scoring system on __all 3 letters__ of the running example, __5 times__ per letter per model
    + the script is already parametric w.r.t. the model: just change `OPENAI_MODEL` (and `OPENAI_BASE_URL=http://localhost:11434/v1` for Ollama)
3. For each model, __collect__:
    + the _scores_ (average, and _standard deviation_ across the 5 runs: is the model _consistent_?)
    + the _agreement_ among models (do they rank candidates in the same way?)
    + the number of _failures_ (e.g. invalid JSON, validation errors)
    + _latency_ (wall-clock time per request) and _tokens_ used (from `response.usage`), hence _cost_
4. Summarise the results in a __table__, and motivate your choice


---

## Exercise 1: Comparing Models on the Running Example (pt. 2)

### Decision points and hints

- Same idea as step 5 of [Exercise 2 of the validating lecture](../validating/#/exercise-id-tests), now with _costs_ and _latency_; a plain script, as [DeepEval or MLflow](../validating/#/eval-frameworks) score _one_ system at a time (MLflow would work too: one run per model)
- How to automate the runs?
    * e.g. a script looping over models × letters × repetitions, writing one row per run in a CSV file
    * reuse the caching mechanism of [Exercise 1 of the LLM-as-a-Service lecture](../llmaas/#/exercise-caching)? (careful: caching would hide the variance!)
- How to measure time?
    * e.g. `time.perf_counter()` before and after the request
- How to compute costs?
    * `score_letter(...)` only returns the parsed `LetterInfo`: adapt it to also return the whole `response` (or its `usage`)
    * multiply `usage.prompt_tokens` and `usage.completion_tokens` by the prices listed in the zoo (Open Router also reports `usage.cost` directly)
- How to deal with rate limits of free models?
    * reuse the retry mechanism of [Exercise 2 of the LLM-as-a-Service lecture](../llmaas/#/exercise-retry)
- What if models disagree?
    * which one is _right_? you need a __reference__: e.g. score the letters yourself, and compare each model against your scores

### How to test it?

- the table should contain 3 models × 3 letters × 5 runs = 45 rows (minus failures, which should be _counted_, not hidden)
- re-run the script with a _different temperature_ (e.g. `0` vs. `1`), and check whether the standard deviation changes (with 5 runs and coarse scores, it may not)

> __Solution__: a walkthrough follows in the next (vertical) column — try on your own first!

{{% /section %}}

---

{{% section %}}

{{< slide id="compare-models-solution" >}}

## Exercise 1: Comparing Models on the Running Example — Solution

> ⚠️ The __walkthrough of a possible solution__ is about to start

- do __not__ proceed until you have _attempted_ [the exercise](#/compare-models) on your own
- press → to _skip_ it, ↓ to _see_ it
- the code is on the `master` branch of [`lab-snippets`](../#/lab-snippets-exercises) (while you cloned the `exercises` branch)

---

## Exercise 1 — Solution: Shortlist, Reference, and Clients

> _Step 1_: __shortlist__ 3 models (and fix a _reference_ to compare them against)

{{% multicol %}}
{{% col class="col-8" %}}
{{% code path="static/lab-snippets/snippets/lecture_governance/exercise1/compare_models.py" from="22" to="34" %}}
{{% /col %}}
{{% col %}}
- models are passed on the command line as `MODEL` (Open Router) or `MODEL@BASE_URL` (e.g. Ollama): _one_ script, many providers, thanks to OpenAI-compatible APIs
- `REFERENCE` = the committee's __own__ scores: without it, one can tell whether models _agree_, not who is _right_
- `max_retries=0`: retries are handled explicitly (next slide)
- `base_url`, `api_key`: imported from [Example 1 of the Prompt Engineering lecture](../prompting/#/letter-scoring) (i.e. `OPENAI_BASE_URL`, `OPENAI_API_KEY`)
- env vars: `REPETITIONS` (runs per letter), `TEMPERATURE` (default: the provider's), `COMMITTEE_OUTPUT` (directory of the CSV file)
{{% /col %}}
{{% /multicol %}}

---

## Exercise 1 — Solution: Scoring a Letter, Keeping the Usage

> _Step 2_: adapt `score_letter(...)` to return the __whole response__, not just the parsed `LetterInfo`

{{% multicol %}}
{{% col class="col-8" %}}
{{% code path="static/lab-snippets/snippets/lecture_governance/exercise1/compare_models.py" from="37" to="48" %}}
{{% /col %}}
{{% col %}}
- same prompt and schema as [Example 1 of the Prompt Engineering lecture](../prompting/#/letter-scoring) (imported, not copied): we compare _models_, not prompts
- the response carries `usage`, hence _tokens_ and _cost_
- `with_retries` (from [Exercise 2 of the LLM-as-a-Service lecture](../llmaas/#/exercise-retry)) copes with _rate limits_ of free models
- __no caching__: it would hide the _variance_
{{% /col %}}
{{% /multicol %}}

---

## Exercise 1 — Solution: One Run = One Row

> _Steps 2–3_: run once, and __collect__ score, _failures_, _latency_, _tokens_, and _cost_

{{% multicol %}}
{{% col class="col-8" %}}
{{% code path="static/lab-snippets/snippets/lecture_governance/exercise1/compare_models.py" from="51" to="64" %}}
{{% /col %}}
{{% col %}}
- _failures_ (refusals, invalid JSON, validation errors) are __rows too__: counted, not hidden
- latency via `time.perf_counter()`: wall-clock, _retries included_ (what users would actually wait)
- `usage.cost` is an Open Router _extension_: elsewhere, multiply tokens by the prices in the zoo
{{% /col %}}
{{% /multicol %}}

---

## Exercise 1 — Solution: Summarising per Model

> _Step 4_: one line per model, comparing __mean ± sd__ against the _reference_

{{% multicol %}}
{{% col class="col-8" %}}
{{% code path="static/lab-snippets/snippets/lecture_governance/exercise1/compare_models.py" from="67" to="84" %}}
{{% /col %}}
{{% col %}}
- `statistics` (Python's standard library): `mean`, and `pstdev` (_population_ standard deviation)
- `dict.fromkeys(...)`: the models, _de-duplicated_ but in order
- _standard deviation_ per letter → __consistency__ of each model
- mean absolute _error_ w.r.t. the reference → who is __right__
- _ranking_ of candidates → __agreement__ among models (compare the rankings across lines)
- failures, latency, tokens, cost → the _other_ dimensions of the choice
{{% /col %}}
{{% /multicol %}}

---

## Exercise 1 — Solution: The Main Loop

> _Automate_ the runs: models × letters × repetitions, raw data to CSV, summary as a __table__

{{% multicol %}}
{{% col class="col-8" %}}
{{% code path="static/lab-snippets/snippets/lecture_governance/exercise1/compare_models.py" from="92" to="108" %}}
{{% /col %}}
{{% col %}}
- 3 models × 3 letters × 5 runs = __45 rows__, saved in `output/model-comparison.csv` for further analysis
- `csv.DictWriter` (standard library): writes `dict`s as CSV rows, one column per key
- the summary is printed as a _Markdown table_ (by `markdown(...)`, a tiny helper in the same file): ready to be pasted into the [decision record](#/decision-record) of Exercise 2
- try `TEMPERATURE=0` vs. `TEMPERATURE=1`, and compare the _standard deviations_ (with 5 runs and 1–5 scores, a difference is not guaranteed)
{{% /col %}}
{{% /multicol %}}

---

## Exercise 1 — Solution: Project Structure

Files of this solution, in the [`lab-snippets`]({{< github-url repo="lab-snippets" >}}) repository (`master` branch):

<div class="highlight"><pre tabindex="0" style="background-color:#f8f8f8;"><code class="nohighlight" data-noescape>lab-snippets/
├── data/
│   ├── <a href="../lab-snippets/data/letter-jean-dupont.txt">letter-jean-dupont.txt</a>                # inputs (running example)
│   ├── <a href="../lab-snippets/data/letter-mario-rossi.txt">letter-mario-rossi.txt</a>
│   ├── <a href="../lab-snippets/data/letter-mohammed-ali.txt">letter-mohammed-ali.txt</a>
│   └── <a href="../lab-snippets/data/__init__.py">__init__.py</a>                           # helpers to locate data files
├── snippets/
│   ├── lecture_llmaas/
│   │   └── exercise2/
│   │       └── <a href="../lab-snippets/snippets/lecture_llmaas/exercise2/repl_chat_retry.py">repl_chat_retry.py</a>            # with_retries (reused)
│   ├── lecture_prompting/
│   │   └── example1/
│   │       └── <a href="../lab-snippets/snippets/lecture_prompting/example1/letter_scoring_openai.py">letter_scoring_openai.py</a>      # prompt and schema (reused)
│   └── lecture_governance/
│       └── exercise1/
│           └── <a href="../lab-snippets/snippets/lecture_governance/exercise1/compare_models.py">compare_models.py</a>             # the solution
└── <a href="../lab-snippets/pyproject.toml">pyproject.toml</a>                            # dependencies of all snippets</code></pre></div>

```bash
poetry run python -m snippets -l governance -x 1                       # default shortlist
poetry run python -m snippets -l governance -x 1 MODEL1 MODEL2@URL ...  # custom shortlist
```

- env vars: `OPENAI_API_KEY` (and `OPENAI_BASE_URL`), `REPETITIONS` (default `5`), `TEMPERATURE`, `COMMITTEE_OUTPUT` (default `output/`)

{{% /section %}}

---

# Responsibility Remains Human

---

{{% section %}}

{{< slide id="enveloping" >}}

## Enveloping: the world adapting to AI

- Machines work well only in environments _shaped_ around them
    + a dishwasher does not wash dishes as we do: we build a __box__ where a simple machine can succeed
    + industrial robots work in _cages_, robot lawnmowers need _perimeter wires_, self-driving cars need _mapped_ and well-marked roads
- __Enveloping__ = adapting the _environment_ (and our own _behaviour_) so that AI can operate in it (cf. [Floridi, 2011](https://doi.org/10.1007/s13347-011-0042-7))
    + digital data, sensors, standard formats, and APIs progressively turn the world into a place where machines can _act_
- LLMs are _agency without intelligence_ ([Floridi, 2023](https://doi.org/10.1007/s13347-023-00621-y)): they succeed _because_ much of our world is already made of text and data
    + recall: _intelligence_, _autonomy_, and _agency_ are separable dimensions ([genai lecture](../genai/#/genai-uses))

{{% fragment %}}
> __Question__: when we envelop the world for AI, _who_ decides what changes, and does anyone _notice_?
{{% /fragment %}}

---

## Enveloping in the age of LLMs: examples

| What is adapted | How | For which AI |
|---|---|---|
| Websites | [`llms.txt`](https://llmstxt.org/) files, Markdown versions of pages, agent-friendly APIs | LLM crawlers, coding assistants |
| Web content | _generative engine optimisation_: content rewritten to be cited in LLM answers ([Aggarwal et al., 2024](https://arxiv.org/abs/2311.09735)) | AI search engines |
| Software | MCP servers, tool docstrings, structured outputs (cf. [agents](../agents/#/tools-concept) lecture) | agents |
| Code bases | `AGENTS.md` / `CLAUDE.md` files, skills (cf. [skills](../skills/) lecture) | coding assistants |
| Processes | forms, documents, and tickets re-designed to be _machine-readable_ | extraction pipelines |
| People | applicants writing CVs for screening software, authors hiding prompts for AI reviewers in their papers | classifiers, scorers |

- Most of these are _reasonable_ engineering choices...
- ... but they change how people _write_, _work_, and are _evaluated_, often without anyone __deciding__ it

---

## Bad vs. good enveloping

{{% multicol %}}
{{% col %}}
#### _Bad_ enveloping: __silent__ adaptation

- the process shrinks to what the model handles well
    + e.g. "typed PDFs in English only", because extraction fails on the rest
- people learn to _please the model_, rather than to pursue the goal
    + e.g. keyword stuffing, instructions hidden for AI readers
- criteria live _implicitly_ in prompts and weights
    + nobody can say _what_ is evaluated, nor contest it
- the adaptation is __not__ decided, documented, or reversible
{{% /col %}}
{{% col %}}
#### _Good_ enveloping: __explicit__, __contestable__ representations

- adapt the world through _artefacts_ humans can read: __schemas__, __checklists__, __plans__, __tool contracts__, __process models__
- these artefacts are _published_, _versioned_, and can be _challenged_
- the LLM fills them in, software and humans __verify__ them
    + recall: LLMs _propose_, software _verifies_ ([genai](../genai/)), cf. [LLM-Modulo](../agents/#/planning)
- what the AI does not handle is handled _by hand_, not dropped
{{% /col %}}
{{% /multicol %}}

> __Rule of thumb__: if the world must adapt to the AI, make the adaptation _visible_ and _contestable_: an artefact, not a habit

---

## Enveloping in the running example

Recall the [running example](../#/running-example) (PhD admission committee assistant):

{{% multicol %}}
{{% col %}}
#### Good: explicit

- the letter [checklist](../prompting/#/exercise-checklist) makes the evaluation criteria __explicit__: they can be published in the call for applications
- extraction _schemas_ (Pydantic) state which fields matter, and code validates them
- uncertain fields are _flagged_ for humans, not silently guessed
{{% /col %}}
{{% col %}}
#### Bad: silent

- candidates learn which words "the AI likes", and write letters for the scorer
    + or _inject_ instructions into their documents (cf. [prompt injection](../agents/#/security))
- the call restricts the accepted formats to what extraction handles, without saying why
- the committee stops reading letters, and reads _scores_
{{% /col %}}
{{% /multicol %}}

> The last item is no longer about the _world_ adapting to AI, but about the _people_ using it: see next slides

---

{{< slide id="responsibility" >}}

## Responsibility remains human: the general concept

- An AI system cannot be held _accountable_: it cannot be sanctioned, has no duties, cannot answer for its outputs
    + accountability stays with _people_ and _organisations_: providers, deployers, the humans in the loop
    + e.g. in the Italian public administration, the official remains solely responsible ([L. 132/2025](#/regulation), Art. 14)
- Yet learning, autonomous systems open a _responsibility gap_: nobody fully controls, nor can fully predict, their behaviour ([Matthias, 2004](https://doi.org/10.1007/s10676-004-3422-1))
- The usual remedy is a _human in the loop_... who risks becoming a __moral crumple zone__ ([Elish, 2019](https://doi.org/10.17351/ests2019.260))
    + the human with _little actual control_ absorbs the blame when the system fails, protecting the system itself
    + e.g. the safety driver of a self-driving car, the official signing an AI-drafted decision
- Human oversight works only if the human can _actually_ understand, question, and override the output

{{% fragment %}}
> __Responsibility remains human__: systems must be designed so that humans can _exercise_ it, not just _sign_ for it
{{% /fragment %}}

---

## Biases in LLM-agent use

| Bias | What happens | LLM-specific twist |
|---|---|---|
| __Over-trust__ (_automation bias_, _complacency_) | humans accept automated outputs without checking them: they miss errors, or follow wrong advice ([Parasuraman & Manzey, 2010](https://doi.org/10.1177/0018720810376055)) | outputs are _fluent_ and look like expert work; checking a long output costs more than accepting it |
| __Artificial salience__ | what the system _shows_ or _highlights_ becomes what humans _attend to_, the rest is ignored (_anchoring_) | summaries, scores, and rankings _frame_ the decision before the human reads the sources |
| __False certainty__ | humans read confidence where there is none | LLMs use the same assertive tone whether right or wrong; their verbalised confidence is poorly _calibrated_ ([Xiong et al., 2024](https://arxiv.org/abs/2306.13063)) |

- Expertise and practice do __not__ eliminate automation bias ([Parasuraman & Manzey, 2010](https://doi.org/10.1177/0018720810376055))
- Telling users to "be careful" does not fix overreliance, and some mitigations (e.g. explanations) can even _increase_ it ([Passi & Vorvoreanu, 2022](https://www.microsoft.com/en-us/research/publication/overreliance-on-ai-literature-review/))

---

## Automation bias in the law

- The EU AI Act names automation bias __explicitly__: high-risk systems must enable their overseers ([Art. 14(4)](https://artificialintelligenceact.eu/article/14/)):
    + (a) to _understand_ the system's capacities and limitations, and to _monitor_ it
    + (b) "to remain aware of the possible tendency of automatically relying or over-relying on the output [...] (__automation bias__)", in particular for systems providing _recommendations_ for decisions taken by people
    + (c) to correctly _interpret_ the output
    + (d) to decide _not_ to use it, or to _disregard_, _override_, or _reverse_ its output
    + (e) to _interrupt_ it (a "stop" button)
- __Deployers__ must assign oversight to people with the necessary _competence_, _training_, and _authority_ ([Art. 26(2)](https://artificialintelligenceact.eu/article/26/)), and support their staff's _AI literacy_ (Art. 4)
- __GDPR__ (Art. 22): rubber-stamping does __not__ turn an automated decision into a human one
    + human involvement must be _meaningful_, by someone with the authority and competence to change the decision ([WP29 guidelines on automated decision-making](https://ec.europa.eu/newsroom/article29/items/612053), endorsed by the EDPB)

---

{{< slide id="countermeasures" >}}

## Countermeasures: designing for real oversight

| Countermeasure | Against | How, in practice |
|---|---|---|
| __Evidence next to outputs__ | over-trust | show the _source_ (picture, sentence, document) supporting each field or claim: no evidence $\rightarrow$ no claim |
| __Surfaced uncertainty__ | false certainty | flag low-agreement fields (cf. [self-consistency](../prompting/#/prompting-techniques)), never pre-fill them |
| __Independent judgement first__ | salience | humans judge (at least a sample) _before_ seeing the AI output, then compare |
| __Neutral presentation__ | salience | do not rank, sort, or colour by AI score until humans have reviewed |
| __Friction for irreversible actions__ | over-trust | require an approval with a written motivation (cf. [human-in-the-loop tools](../agents/#/exercise-decide)) |
| __Monitoring of overrides__ | rubber-stamping | too many overrides: the AI is unreliable; _too few_: humans may have stopped checking |
| __Training__ | all | teach the system's _failure modes_ (e.g. prompt injection), not just its features |
| __Logging and tracing__ | lack of accountability | who decided what, based on which output, with which model and prompt version |

> Oversight is a _feature to engineer_, with its own requirements and tests, not a checkbox

---

## Human oversight in the running example

{{% multicol %}}
{{% col %}}
#### Rubber-stamp design

- the assistant extracts fields and scores letters
- the committee sees a _ranked list_ of candidates, with scores
- a member "approves" the ranking
- nobody can tell whether the letters were read
{{% /col %}}
{{% col %}}
#### Design for oversight

- fields shown next to the source picture; uncertain fields _flagged_
- each letter score shown with the _sentences_ supporting each checklist item
- candidates listed _alphabetically_ until reviewed
- a sample of letters scored _blindly_ by a member first; disagreements discussed
- rejections need a written, _human_ motivation
- override rate monitored _in both directions_
{{% /col %}}
{{% /multicol %}}

> These choices are part of the _human oversight_ decision of [Exercise 2](#/decision-record)

{{% /section %}}

---

{{% section %}}

{{< slide id="decision-record" >}}

## Exercise 2: A Governance Decision Record for the Running Example (pt. 1)

{{% small "85%" %}}

> __Goal__: the University asks the committee to _justify_ the adoption of the admission assistant, before using it on real applications

> __Deliverable__: a document (e.g. `decision-record.md`), in [`snippets/lecture_governance/exercise2/`](../lab-snippets/snippets/lecture_governance/exercise2/__init__.py) of [`lab-snippets`](../#/lab-snippets-exercises)

### TO-DO List

Write a short (2–4 pages) __decision record__, answering:

1. __Regulatory classification__: is the system _high-risk_ under the EU AI Act? Which _obligations_ follow for the University (as _provider_ and/or _deployer_? cf. Art. 25)? Which GDPR _obligations_ apply to candidates' documents?
2. __Deployment__: cloud API, hosted open model, or on-premises? Support the choice with a _cost estimate_ (number of applications per year × tokens per application × price, vs. hardware) and _privacy_ considerations
3. __Model__: which model? Support the choice with the results of [Exercise 1](#/compare-models), and with the model's _documentation_
    + apply the [pre-adoption checklist](#/open-models-checklist) to the __exact checkpoint__: licence, multimodal restrictions, derivatives, AI Act role
4. __Technique__: which parts rely on prompting / structured output / tools / RAG? Why not fine-tuning?
5. __Human oversight__: what do humans _review_, with which [countermeasures](#/countermeasures) to _automation bias_? Who is _accountable_?
6. __Monitoring__: what is _logged_, and when is the decision _re-assessed_ (e.g. model deprecation, new regulations)?

{{% /small %}}

---

## Exercise 2: A Governance Decision Record for the Running Example (pt. 2)

### Decision points and hints

- Take inspiration from _Architecture Decision Records_ (ADRs, cf. <https://adr.github.io/>): _context_, _options considered_, _decision_, _consequences_
- Use the _five dimensions_ (quality, cost, control, compliance, time-to-market) as the evaluation criteria for each option, possibly in a table
- For regulation, cite the __article__ of the law supporting each claim
- For costs, state your _assumptions_ explicitly (e.g. tokens per document), and compute a _break-even_ point
- Be explicit about what the system does __not__ decide: e.g. scores as _suggestions_ to the committee, never automatic rejections
- Be explicit about what the process _adapts_ to the assistant ([enveloping](#/enveloping)): e.g. what candidates are told about how their documents are evaluated

### How to assess it?

- Could a colleague _reproduce_ your choice from the record alone?
- Would the record survive a question from the University's _Data Protection Officer_?
- Does the record say _when_ it should be revised?

> __Solution__: a walkthrough follows in the next (vertical) column — try on your own first!

{{% /section %}}

---

{{% section %}}

{{< slide id="decision-record-solution" >}}

## Exercise 2: A Governance Decision Record for the Running Example — Solution

> ⚠️ The __walkthrough of a possible solution__ is about to start

- do __not__ proceed until you have _attempted_ [the exercise](#/decision-record) on your own
- press → to _skip_ it, ↓ to _see_ it
- the sample record is on the `master` branch of [`lab-snippets`](../#/lab-snippets-exercises) (while you cloned the `exercises` branch):
  [`decision-record.md`](../lab-snippets/snippets/lecture_governance/exercise2/decision-record.md), an _ADR_-like document (status, context, sections 1–6, consequences)
- below, a __summary__ of its key sections: read the full record for the details (and the article of the law behind each claim)

---

## Exercise 2 — Solution: Regulatory Classification

> _Decision 1_: the system is __high-risk__, and the University is both its _provider_ and its _deployer_

{{% multicol %}}
{{% col %}}
#### EU AI Act

- _high-risk_: "access or admission" to education (Art. 6(2), Annex III 3(a)); the "preparatory task" derogation (Art. 6(3)) is __not__ claimed: scoring _materially influences_ the outcome; and anyway, scoring candidates is _profiling_, which Art. 6(3) (last subparagraph) makes always high-risk
- University = __provider__ (it builds the system on a general-purpose model): risk management, logging, oversight by design, conformity assessment, registration (Art. 9–17, 43, 49)
- University = __deployer__ (and public body): trained oversight, logs ≥ 6 months, FRIA (Art. 26–27); candidates' right to explanation (Art. 86)
- applies from 2 Dec 2027, but we comply __from the first use__
{{% /col %}}
{{% col %}}
#### GDPR, Italian law, UniBo policy

- lawful basis: _public interest_ task (Art. 6(1)(e))
- _special categories_ may appear __incidentally__ (e.g. courses revealing religion): never used for scoring (Art. 9)
- __no solely automated decisions__ (Art. 22): scores are _suggestions_
- _DPIA_ required (Art. 35), mergeable with the FRIA; external providers are _processors_ under a DPA (Art. 28)
- L. 132/2025 (Art. 14): in the public administration AI is only _instrumental_, the official stays responsible
{{% /col %}}
{{% /multicol %}}

---

## Exercise 2 — Solution: Deployment Options and Decision

{{% small "90%" %}}

> _Decision 2_: the __five dimensions__ as criteria; 500 applications/year ≈ 17.5M input + 2.5M output tokens/year

| Option | Quality | Cost per year | Control | Compliance | Time-to-market |
|---|---|---|---|---|---|
| A. proprietary API (e.g. Claude Haiku 4.5) | high | ≈ \\$30 | low: snapshots can be pinned, but are _retired_ by the vendor | DPA + transfer safeguards; data leaves the University | days |
| B. open-weight model, hosted by an EU provider (e.g. Mistral La Plateforme, Scaleway, OVHcloud) | medium-high | ≈ \\$1–10 (cf. the [worked example](#/cost-example)) | medium: pinned checkpoint | DPA; data stays in the EU | days |
| C. open-weight model, on-premises (24 GB GPU) | medium | ≈ €2.5k upfront + energy + maintenance | full | data never leaves the University | weeks |

- _break-even_ of C vs. A or B: __never__, at this volume: C's yearly _running_ cost alone (GPU amortised over 3 years + energy ≈ \\$1.2k, cf. the [break-even chart](#/cost-breakeven)) exceeds A's and B's yearly bills → at this scale, __cost is not the deciding factor__: compliance and control are
- __Decision__: __B__ for the pilot, with _the same model_ runnable on-premises (C) should the DPO object; A discarded: pinned snapshots (cf. `gpt-4o-2024-08-06` in [LLM-as-a-Service](../llmaas/#/model-zoos)) are _retired_ on the vendor's schedule, forcing re-validation; and data would leave the University
- _Decision 3_ (model): a __decision rule__ applied to Exercise 1's table (no failures, lowest error, sd ≤ 0.5, then latency and cost), whose cells are left as _[Ex. 1]_ __placeholders__, to be filled from __your__ run

{{% /small %}}

---

## Exercise 2 — Solution: Human Oversight

> _Decision 5_: what is __reviewed__ by whom, who is __accountable__, and how [automation bias](#/countermeasures) is countered

{{% multicol %}}
{{% col %}}
#### Review and accountability

- every _extracted field_ is shown next to the source picture; flagged fields are confirmed by the secretary
- every _letter score_ is shown with its checklist; overrides are logged with a reason
- committee members __decide__, under their name; the chair is __accountable__ for the final ranking, and answers requests for explanation
- members are _trained_ on the assistant's limitations (e.g. prompt injection in documents; scores are not grades)
- [enveloping](#/enveloping), explicitly: checklist and schemas are _published_ in the call; formats the assistant cannot handle are processed by hand
{{% /col %}}
{{% col %}}
#### Countermeasures against automation bias (Art. 14(4)(b))

- _independent judgement first_: 20% of letters are scored by a member __before__ seeing the assistant's score
- _evidence, not verdicts_: each satisfied criterion comes with the supporting sentence of the letter
- _no false certainty_: uncertain fields are never pre-filled; candidates are listed _alphabetically_, not by score, until all are reviewed
- _friction_: a rejection needs a written motivation by a member, not copied from the assistant
{{% /col %}}
{{% /multicol %}}

---

## Exercise 2 — Solution: Monitoring

> _Decision 6_: what is _logged_, and when the decision is _re-assessed_

- _logged_: model and checkpoint, prompts' version, tool calls, extractions, scores, human overrides
- _override rate_ monitored __in both directions__: too many overrides $\rightarrow$ unreliable assistant; too few (or no disagreement in the blind sample) $\rightarrow$ __rubber-stamping__
- test suites __re-run__ before each admission round, and at every change of prompt, model, or provider
- __re-assess__ when: the model is deprecated or changed, tests fail, overrides exceed 20% or fall below 2% in a round, regulations or guidelines change, the DPO asks, or by the _revise-by_ date

> _Consequence_: the committee's workload moves from _reading_ to __reviewing__, and reviews must be real, not rubber stamps

---

## Exercise 2 — Solution: Project Structure

Files of this solution, in the [`lab-snippets`]({{< github-url repo="lab-snippets" >}}) repository (`master` branch):

<div class="highlight"><pre tabindex="0" style="background-color:#f8f8f8;"><code class="nohighlight" data-noescape>lab-snippets/
└── snippets/
    └── lecture_governance/
        ├── exercise1/
        │   └── <a href="../lab-snippets/snippets/lecture_governance/exercise1/compare_models.py">compare_models.py</a>   # produces the results table (Exercise 1)
        └── exercise2/
            └── <a href="../lab-snippets/snippets/lecture_governance/exercise2/decision-record.md">decision-record.md</a>  # the decision record (this solution)</code></pre></div>

- nothing to run: the deliverable is a _document_
- to fill in its _[Ex. 1]_ placeholders, run `poetry run python -m snippets -l governance -x 1`, and paste the printed table

{{% /section %}}

---

{{% section %}}

{{< slide id="check-your-understanding" >}}

{{% import path="reusable/check-your-understanding.md" %}}

---

## Check your understanding (1/5)

### Making and documenting choices

{{% small "80%" %}}

1. [_notions, theoretical_] What is AI governance in an organisation, and which decisions belong to it? Explain why choosing an architecture or model can be a governance decision even before a legal question arises.

2. [_reasoning, theoretical_] How would you compare two plausible designs when one offers better quality and faster delivery, while the other offers more control and easier compliance? Explain how quality, cost, control, compliance, and time-to-market can conflict, and what evidence would justify your choice.

3. [_know-how, practical_] A university wants to process applicants' documents with an LLM. How would you compare a proprietary API, a third-party host of an open model, and an on-premises deployment? Identify who handles the data and operations in each case, and when a hybrid arrangement would help.

4. [_reasoning, practical_] How would you estimate whether paying per request or running your own model is cheaper for a particular workload? State the assumptions you would need, including volume, token use, hardware utilisation, labour, and maintenance, and explain why the cheapest option may still be unsuitable.

{{% /small %}}

---

## Check your understanding (2/5)

### Rules and responsibilities

{{% small "80%" %}}

5. [_notions, practical_] Which different questions are answered by data-protection law, AI-specific regulation, national law, institutional policy, provider contracts, and model licences? Explain why satisfying one layer does not settle the others.

6. [_know-how, practical_] Before sending identifiable application documents to an external LLM provider, what would you investigate and document? Discuss purpose and minimisation, the controller–processor relationship, retention and logs, international transfers, impact assessment, and the possibility of significant automated decisions.

7. [_reasoning, practical_] Why can the same model be used in one minimal-risk application and in another application subject to high-risk obligations? Apply this distinction to a system that scores applicants, and explain what changes if its output merely informs a committee rather than automatically rejecting people.

8. [_know-how, practical_] An organisation builds an admission assistant on top of a third-party general-purpose model. How would you identify the model provider, the system provider, the deployer, and affected people? What kinds of duties would you examine for each role, including human oversight, documentation, monitoring, and transparency?

9. [_reasoning, practical_] An AI system seems permissible under a general EU rule, but a national rule or the organisation's policy imposes tighter conditions. How should engineers handle this during design and procurement, and who should help resolve uncertain interpretations?

{{% /small %}}

---

## Check your understanding (3/5)

### Openness, licensing, and sovereignty

{{% small "80%" %}}

10. [_notions, theoretical_] In what different senses can an AI model be called “open”? Explain what weights, code, training recipe, data or data information, documentation, and licences each let a user inspect or do, and why downloadable weights alone do not establish reproducibility.

11. [_reasoning, practical_] A model is advertised as “open source.” How would you examine that claim for both practical reuse and auditability? Explain why a normative definition of open-source AI and a regulatory exemption for open general-purpose models may set different thresholds.

12. [_know-how, practical_] A team plans to fine-tune, merge, or distil an open-weight model and sell access to the result. What exactly would you check before proceeding? Include the checkpoint and licence version, upstream models, training data, outputs, downstream distribution, and the team's possible regulatory role.

13. [_reasoning, theoretical_] What might an organisation mean by “sovereign AI”? Distinguish where a model was developed, where it runs, and how much of its construction can be audited. How would you assess a local-language or nationally developed model without assuming its origin makes it better, more open, or more suitable for production?

{{% /small %}}

---

## Check your understanding (4/5)

### Choosing techniques and models

{{% small "80%" %}}

14. [_know-how, theoretical_] A system fails because it lacks current facts, must perform actions, follows a repeatable procedure, and sometimes produces the wrong style. Which of prompting, RAG, tools or agents, skills, workflows, and fine-tuning might address each problem? How do these techniques differ in cost, control, compliance, and time-to-market, and how would you add complexity only where evidence warrants it?

15. [_know-how, practical_] How would you form a shortlist of models for a real application? Separate hard constraints from qualities you would rank, and explain what model cards, system cards, dataset documentation, provider terms, and your own tests can and cannot establish.

16. [_reasoning, theoretical_] Why might a model that leads a public benchmark or leaderboard perform poorly in your application? Discuss benchmark saturation, contamination, changing test conditions, task mismatch, and the difference between a reported capability and a dependable workflow outcome.

17. [_reasoning, theoretical_] What can an agentic benchmark establish about an agent's capabilities? Discuss the influence of the harness, task representation, repeated-run reliability, and the way the goal was achieved.

18. [_know-how, practical_] How would you compare several models for scoring applicants' letters? Design a small evaluation that considers a human reference, repeated runs, disagreement, invalid outputs, latency, and cost, and explain how you would choose a model and know when to revisit the choice.

{{% /small %}}

---

## Check your understanding (5/5)

### Human responsibility and oversight

{{% small "80%" %}}

19. [_reasoning, theoretical_] What does it mean to adapt a process or its users to an AI system? Contrast an explicit, contestable change to an admission procedure with a silent change that favours what the model handles well. Who should be able to notice and challenge such adaptations?

20. [_reasoning, theoretical_] Why can placing a human “in the loop” fail to provide meaningful oversight? Explain the responsibility gap, automation bias, artificial salience, and false certainty, and how a nominal approver can end up bearing blame without real control.

21. [_know-how, practical_] Design the committee's review of AI-extracted facts and suggested scores so that members can exercise independent judgement. Explain what evidence they see, when they see the AI's ranking, how uncertainty and overrides are handled, and how you would detect rubber-stamping over time.

22. [_know-how, practical_] What would you put in a governance decision record before deploying an admission assistant? Explain how a colleague could reconstruct the regulatory classification, alternatives, deployment and model choice, evaluation evidence, human responsibilities, monitoring plan, and conditions that trigger reconsideration.

{{% /small %}}

{{% /section %}}

---

{{% import path="reusable/back.md" %}}
