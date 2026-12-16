+++

title = "[IAg] Generative AI 101"
description = "Gentle Introduction to Generative AI"
outputs = ["Reveal"]

+++

# Generative AI 101

{{% import path="reusable/footer.md" %}}

---

{{< slide id="intro" >}}

## __GenAI__: _Generative_ Artificial Intelligence

<!-- > [Systems based on] <br> -->
_AI_ algorithms capable of __automatically generating__ _content_, e.g.:
- _text_
- images
- audio and/or video
- [source] code
- ...

(cf. [Policy for the ethical and responsible use of Generative Artificial Intelligence in teaching and research activities](https://www.unibo.it/it/allegati/policy-per-un-uso-etico-e-responsabile-dell2019intelligenza-artificiale-generativa-nelle-attivita-di-didattica-e-ricerca/@@download/file/Policy-Generative-AI.pdf))

---

## GenAI through _Foundation Models_ (FM)

+ Large _neural networks_ that learn to _process_, _"understand"_, and _produce_ [not necessarily] __structured__ and __unstructured__ data
+ __trained__ on _large_ amounts of data, and with _large_ computational resources, to __do a bit of everything__
    - with the idea that they can later be __specialized__ for _specific tasks_

<br>
{{< image src="./foundation-models.svg" max-h="60vh" alt="Foundation models concept">}}

---

## __Terminology__: Foundation Models vs. _Large Language Models_

{{< image src="./fm-vs-llm.svg" width="80%" max-h="70vh" alt="Venn diagram explaining how LLMs are a specific case of foundation models" link="https://thebabar.medium.com/essential-guide-to-foundation-models-and-large-language-models-27dab58f7404" >}}

---

## Basic Operation of LLMs

{{< image src="./next-word-prediction.svg" width="100%" max-h="55vh" alt="Next token prediction: the LLM outputs a probability distribution over the next token, from which the next token is sampled">}}

- LLMs have learned to __predict__ the _next word_ (actually, _token_) in a _text_ given the _previous context_
    * similar to the _predictive_ keyboard on mobile phones, but much more _complex_ and _powerful_
    * the next token is __sampled__ from the predicted distribution: the _temperature_ parameter controls how _random_ the choice is
- In other words, LLMs have learned how to use __natural language__
- Foundation models can combine input/output text with other modalities (e.g. images, audio, video)
    * e.g. accepting text + image as input, and producing text + image as output, or any combination of these modalities
- This makes them very good at dealing with __unstructured__ data, either in input or output

---

{{< slide id="tokens" >}}

## About Tokens

- LLMs do not process _characters_ nor _words_, but __tokens__: chunks of text, as defined by the model's [tokenizer](https://huggingface.co/learn/llm-course/chapter2/4)
    + you may think that __token $\approx$ word__, but this actually depends on the specific tokenization algorithm

{{< image src="./tokenization.svg" max-h="45vh" alt="Example of how a sentence is split into tokens" >}}

- Tokens are the __unit of measure__ for LLMs:
    + the _context window_ is the maximum number of tokens a model can process in a single request (cf. [context management](../prompting/#/context-management))
    + the _cost_ of using LLMs as services is commonly _per token_ (cf. [Open Router](../llmaas/#/open-router))

---

## Language and Reasoning

- __Natural language__ helps people _communicate_

- It can be used to express _complex_ or _abstract_ concepts

- It can be used to _reason_ about _problems_ and _solutions_
    - however it admits __imprecisions__, due to _ambiguity_, variable interpretations, subjectivity, etc.



> Natural language allows LLMs to use __intuition__ in _reasoning_, like humans do
> <br> (thus __making mistakes__ like humans do)
- $\implies$ LLMs can be very confident in themselves, while saying _incorrect_, _imprecise_, or _made-up_ things
    + a.k.a. __hallucinations__

- better would be to combine LLMs with __symbolic__ AI tools, to get the best of both worlds

---

{{< slide id="dual-system" >}}

## Analogy with Dual-System theory

{{< image src="./dual-system.svg" width="100%" max-h="75vh" alt="Dual-system theory concept">}}

(cf. [Thinking, Fast and Slow](https://en.wikipedia.org/wiki/Thinking,_Fast_and_Slow))

---

{{% section %}}

## GenAI with an _as-a-Service_ consumption model

{{< image src="./llm-concept.svg" width="100%" max-h="70vh" alt="'As-a-Service' consumption model for foundation models" >}}

---

## GenAI with an _as-a-Service_ consumption model

- __Cost__ models:
    + __subscription-based__: you pay a fixed monthly/annual _fee_ to access the service
        * it often still includes _usage_ limits
    + __usage-based__: you pay _in proportion_ to the actual use of the service

- __Consumption__ is measured based on the _computational effort_ required to serve the request:
    + processed _tokens_ (for text)
    + number of _requests_ (often also subject to __rate limits__, e.g. max requests per minute or day)
    + _size_ of the processed data (for images, audio, video)
    + _complexity_ of the specific _model_ used to serve the request

- __Generation__ should be considered a _stochastic_ process by construction

{{% fragment %}}
> - The __quality__ of the service is subject to randomness and _fluctuations_ due to:
>    + service _load_
>    + model choice, and its related _updates_
>    + service _limits_ possibly reached in the current _time window_
>    + chance
{{% /fragment %}}

{{% fragment %}}
> - But also: data _leave your premises_, costs _scale_, provider _lock-in_, GDPR and AI Act apply (cf. [on-premise](../llmaas/#/ollama) models, and the [governance](../governance/#/deployment-options) lecture)
{{% /fragment %}}

{{% /section %}}

---

{{% section %}}

## GenAI _learning_ cycle

{{< image src="./dataflow.svg" width="100%" max-h="70vh" alt="GenAI learning cycle" >}}

---

## GenAI _learning_ cycle — __Consequences__ (pt. 1)

- __Sampling__ __bias__: GenAI knows _only_ what it has been _trained_ on + the pious hope that it learns to _generalize_

- Learning uses data taken __from the Web__ + possible provider-owned __company data__
    + there is documented use of previous users' _interactions_ as _feedback_ for subsequent training

{{% fragment %}}
##

> - __Niche__ information may <u>not</u> be learned correctly (or at all)
> - It is essential to __avoid sharing__ _sensitive_, _confidential_, or _copyrighted_ information
{{% /fragment %}}

---

## GenAI _learning_ cycle — __Consequences__ (pt. 2)

- Learning cycles are extremely __expensive__ in terms of _money_ and _computational resources_...

- ... performed __periodically__ (weeks? months?) to improve the _quality_ of the service
    + the _as-a-Service_ consumption model gives the user transparent access to the _updated_ service


{{% fragment %}}
##

> - __Recent__ information may <u>not</u> have been _learned_ yet
> - There is a risk of receiving __outdated__ or _incomplete_ answers from GenAI
> - GenAI gives the _impression_ of learning __during the conversation__, but its _weights_ are only updated _offline_
>    + within a conversation, it just re-reads the _whole history_ at each turn (cf. [stateless APIs](../llmaas/#/chat-completion-concept))
>    + "_memory_" features of chat apps store notes about the user, and put them back into the _context_ of later conversations
{{% /fragment %}}

---

## Some technological solutions let you _opt out_ of training

{{< image src="./logo-chatgpt.svg" height="2em" >}}
<br/>
{{< image src="./chatgpt-settings/no-learn-4.png" width="100%"  max-h="50vh" alt="ChatGPT settings: the toggle allowing OpenAI to use your conversations to train its models" >}}

(cf. [regulation](../governance/#/regulation) in the governance lecture)

{{% /section %}}

---

{{< slide id="interfaces" >}}

# Main __technological__ solutions

## Categorized by type of __interface__

- _Conversational_: e.g. [ChatGPT](https://chatgpt.com/), [Claude](https://claude.ai/login?returnTo=%2F%3F), [Scite](https://scite.ai)
- _Auto-completion_: e.g. [GitHub Copilot](https://github.com/features/copilot)
- _Programmatic_: e.g. [OpenAI Platform](https://openai.com/api/), [Hugging Face](https://huggingface.co/)
- _In-App_: e.g. [Microsoft 365 Copilot](https://www.microsoft.com/en-us/microsoft-365/copilot)
- _Audio/video editing_: e.g. [Suno](https://suno.com/), [Runway](https://runwayml.com/)
- _Inspection of generated material_: e.g. [GPTZero](https://gptzero.me/), [ZeroGPT](https://www.zerogpt.com/)
    + {{% color "red" %}}unreliable{{% /color %}}: OpenAI itself [withdrew](https://techcrunch.com/2023/07/25/openai-scuttles-ai-written-text-detector-over-low-rate-of-accuracy/) its AI-text classifier, due to its low accuracy
- _Agentic_ (a.k.a. _coding agents_): e.g. [Claude Code](https://code.claude.com/docs), [Codex](https://github.com/openai/codex), [OpenClaw](https://openclaw.ai)

{{% color "red" %}}Non-exhaustive list!{{% /color %}}

---

## __Conversational__ interface

{{% multicol %}}
{{% col %}}
{{< image src="./logo-chatgpt.svg" height="2em" >}}
{{< image src="./interface-conversational.png" width="100%" link="https://chatgpt.com/share/6798dd04-8a98-8008-a751-bc374318bd9e" >}}
{{% /col %}}
{{% col %}}
<br>

- _Textual_ interaction that mimics a (__chat__) _exchange_
    + the user asks, the AI responds _reactively_
- The interface allows entering a __prompt__
    + optionally including _attachments_ (e.g. images, documents)
- Responses are __contextual__
    + i.e., the conversation _history_ affects _future_ responses
- The response contains __text__ (often _formatted_)
    + optionally: _images_, URLs, code

{{% fragment %}}

### Sometimes...

- ... before responding, the AI performs a __Web__ _search_
- important for obtaining _up-to-date_ results

{{% /fragment %}}

{{% /col %}}
{{% /multicol %}}

---

## __Auto-completion__ interface

{{% multicol %}}
{{% col %}}
{{< image src="./logo-copilot.svg" height="2em" >}}
{{< image src="./interface-autocompletion.gif" width="100%" >}}
{{% /col %}}
{{% col %}}
<br>

- The AI _suggests_ a __completion__ for the entered text
    + e.g., code, text, URLs
- The user __accepts__ (even partially) or _ignores_ the suggestion
- Used especially for __programming__ _code_

{{% fragment %}}

### Attention...
- ... __subscription__ pricing model (see [here](https://github.com/features/copilot/plans))
- ... potential __leaks__ of _sensitive_ information
- ... non-negligible __lock-in__ risk

{{% /fragment %}}

{{% /col %}}
{{% /multicol %}}

---

## __Programmatic__ interface

{{% multicol %}}
{{% col class="col-6" %}}
{{< image src="./logo-openai.svg" height="2em" alt="OpenAI logo" >}}
```python
from openai import OpenAI

client = OpenAI()  # reads the API key from the OPENAI_API_KEY env variable

stream = client.chat.completions.create(
    model="gpt-5-mini",
    messages=[
        dict(role="user", content="European countries, one by line")
    ],
    stream=True,  # receive the response token by token
)
for chunk in stream:
    print(chunk.choices[0].delta.content or "", end="")
```

Output (excerpt, may vary):
```plaintext
Albania
Andorra
Austria
Belarus
Belgium
...
```
{{% /col %}}
{{% col %}}
{{% small "85%" %}}

- __Programming language__ interacting with AI
    + e.g., _Python_, JavaScript

- The interaction remains of the _request-response_ type
    + the __program__ sends a _request_, the AI _responds_
    + e.g. with the `openai` library: `chat.completions.create(...)` sends the `messages` of a _chat_ (each with a `role` and a `content`) to a `model`
    + the response comes in _chunks_ (`stream=True`), each carrying a piece (`delta`) of the generated text
    + details in the [LLM-as-a-Service](../llmaas/) lecture

{{% fragment %}}

### Enables

- __Parametric__ prompts, responses processed _automatically_
    + e.g. `list of LOCALITIES in AREA, one by line`
        + where `LOCALITIES` $\in$ {`cities`, `regions`, `states`}
        + and `AREA` $\in$ {`Europe`, `Asia`, `Africa`, `America`, `Oceania`}
        + results _sorted alphabetically_

- Writing __software__ that uses AI as a __service__
    + useful in both _industry_ and _research_

{{% /fragment %}}

{{% fragment %}}

### Attention...
- ... __usage-based__ pricing model (see [here](https://openai.com/api/pricing/))
    + proportional to the number of processed _tokens_
    + prices vary _by model_

{{% /fragment %}}

{{% /small %}}
{{% /col %}}
{{% /multicol %}}

---

## __In-app__ interface

{{% multicol %}}
{{% col %}}
{{< image src="./logo-copilot-office.svg" height="2em" >}}
{{< image src="./interface-inapp.gif" width="100%" >}}
{{% /col %}}
{{% col %}}
<br>

- GenAI integrated into __desktop__ or _web_ __applications__
    + e.g., _Microsoft Office_ (Word, Excel, Outlook)

- support for an internal __conversational__ interface
    + a conversation that is intrinsically _contextualized_

- AI __automates__ _complex operations_ (within the app)
    + e.g., draft _writing_
    + e.g., _generation_ of formulas, charts

{{% fragment %}}

### Attention...
- ... __subscription__ pricing model (see [here](https://www.microsoft.com/en-us/microsoft-365/copilot#plans))
- ... potential __leaks__ of _sensitive_ information
- ... non-negligible __lock-in__ risk

{{% /fragment %}}

{{% /col %}}
{{% /multicol %}}

---

## Interface for __editing__ audio/video content (e.g. _music_)

{{% multicol %}}
{{% col %}}
{{< image src="./logo-suno.svg" height="2em" >}}
{{< image src="./generate-song-1.png" width="100%" >}}
{{% /col %}}
{{% col %}}
- __One-shot__ interaction to generate content
    + _input_: textual description of the content
    + _output_: content

- The interface then allows
    + _playback_ of the content
    + __editing__ of the content
        + e.g., _cutting_ parts, _changing_ key

{{% fragment %}}

### Example

- ["Song of Bacchus" (Lorenzo de' Medici, 1490)](https://it.wikipedia.org/wiki/Il_trionfo_di_Bacco_e_Arianna_(poesia)), rock
    + <https://suno.com/song/cce33ee7-a581-47ae-b9d1-806902e88e47>

{{% /fragment %}}
{{% /col %}}
{{% /multicol %}}

---

## __Agentic__ interface

{{% multicol %}}
{{% col %}}
{{< image src="./claude-code.png" width="100%" alt="A Claude Code session in a terminal: the agent reads files and runs commands to answer the user's request" >}}
{{% /col %}}
{{% col %}}
<br>

- The user assigns a __goal__ (a _task_), not just a question
- The AI works in a __loop__: _plan_ → _act_ → _observe_ → repeat
    + _reads_ files, _runs_ commands, _edits_ code, _searches_ the Web
- It operates within a __workspace__
    + e.g. a repository, the file system, a shell (_locally_ or in a _cloud sandbox_)
- The user __supervises__
    + _approves_ actions, _interrupts_, _reviews_ the changes
- Many front-ends: _CLI_, _IDE_, _desktop_, _web_, even _messaging apps_

{{% fragment %}}

### Attention...
- ... __side effects__: it acts on _your_ machine (e.g. deleted files, leaked secrets)
- ... __prompt injection__ via the files and Web pages it reads
- ... heavy __token consumption__ (subscription or usage-based pricing)
- ... __review__ burden and risk of _over-reliance_
- ... non-negligible __lock-in__ risk

{{% /fragment %}}

{{% /col %}}
{{% /multicol %}}

---

{{< slide id="coding-agents" >}}

## __Agentic__ interfaces (a.k.a. _coding agents_): the landscape

| | Vendor | Front-ends | Models | License |
|---|---|---|---|---|
| [Claude Code](https://code.claude.com/docs) | Anthropic | CLI, IDE, desktop, web | Claude | proprietary |
| [Codex](https://github.com/openai/codex) | OpenAI | CLI, IDE, desktop, web | GPT | Apache-2.0 (CLI) |
| [OpenClaw](https://github.com/openclaw/openclaw) | OpenClaw Foundation | self-hosted, messaging apps (WhatsApp, Telegram, Slack, ...) | any (hosted or local) | MIT |
| [Cursor](https://cursor.com), [Copilot](https://github.com/features/copilot) (agent mode) | Anysphere, GitHub | IDE | various | proprietary |

{{% fragment %}}

### Common anatomy

- An LLM + __tools__ (shell, files, Web) + a __loop__ $\Rightarrow$ an _agent_
    + the software wrapping the LLM (loop, tools, policies) is called the __harness__
- Project-specific instructions in Markdown files (e.g. `CLAUDE.md`, [`AGENTS.md`](https://agents.md))
- Extensible via [__MCP__](https://modelcontextprotocol.io) servers, __skills__, and __hooks__
- __Permission__ modes: from "ask before every action" to "fully autonomous"

{{% /fragment %}}

{{% fragment %}}

These are themselves __LLM-based agentic software__: the kind of system this module teaches you to _build_

{{% /fragment %}}

---

{{% section %}}

{{< slide id="genai-uses" >}}

## Customers buy __automation__, not agents

> Why do people care about software in the first place? (cf. [Introduction to Software Engineering](https://unibo-dtm-se.github.io/course-slides/se-intro/))

- Most people do _not_ care about algorithms, software, or agents _per se_...
- ... they care about __automating__ the _solutions_ to their _problems_
    + algorithms, software, and now _agents_ are just __means__ to that end

- _Classic_ software automates problems which are _repetitive_ and _structured_ enough to be __coded__
- GenAI __widens__ the set of _automatable_ problems
    + to problems which are _linguistic_, _ill-defined_, or about _unstructured_ data
    + i.e. problems which are __hard to code__ explicitly

{{% fragment %}}

### Corollary

- _Autonomy_ is a __cost__ (risks, testing, governance), not a goal
- Aim for the __least autonomy__ that gets the job done (cf. [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents))

{{% /fragment %}}

---

## Three ways engineers exploit GenAI

{{% multicol %}}
{{% col class="col-7" %}}
{{< image src="./genai-uses-venn.svg" width="100%" max-h="75vh" alt="Venn diagram: (1) coding assistants and co-pilots, (2) automating hard-to-code tasks, (3) agents in products; all intersections are possible" >}}
{{% /col %}}
{{% col %}}
1. As __coding assistants__ and _co-pilots_
    + GenAI helps engineers _build_ the software
2. To __automate__ activities which would otherwise be _hard to code_
    + GenAI is a _step_ in a flow decided by the developers
3. To create __agents__ for software _products_
    + GenAI _decides_ (part of) the flow, increasing the product's _autonomy_

{{% fragment %}}

- (1) is about the __process__ (_dev-time_): the product may contain no AI at all
- (2) and (3) are about the __product__ (_run-time_)
    + they are _ends_ of a __spectrum__: _who controls the flow_?
    + the _developer's code_ (__workflow__) vs. the _LLM_ (__agent__)

{{% /fragment %}}

{{% fragment %}}

{{% color "red" %}}Not mutually exclusive!{{% /color %}}

{{% /fragment %}}
{{% /col %}}
{{% /multicol %}}

---

## Each dimension on its own

- (1) only: __coding__ an _ordinary_ Web application (no AI inside) with the help of _Claude Code_
    + cf. [agentic interfaces](#/interfaces)
    + GenAI _speeds up_ development, yet the final product is _classic_ software

- (2) only: a script which __extracts__ _structured_ data from _recommendation letters_
    + the steps are _fixed_ in code (read letter $\rightarrow$ prompt LLM $\rightarrow$ validate output $\rightarrow$ store)
    + the LLM is _one step_ among many: it does _not_ decide what to do next

- (3) only: a customer-support __chatbot__ which _decides_ which tools to call (e.g. look up orders, open tickets)
    + the LLM _chooses_ the next action, based on the conversation
    + the product gains _autonomy_, and so does its _risk profile_

---

## How the dimensions __combine__

| Combination | Example |
|---|---|
| (1) + (2) | the letter-extraction script, written with a _coding assistant_ |
| (2) + (3) | an agent whose _tools_ are themselves LLM-based _workflows_ (e.g. the [GenAI lifecycle example](#/genai-workflow)) |
| (1) + (3) | an agentic _product_ built with a _coding agent_ |
| (1) + (2) + (3) | an assistant for a PhD admission committee (our [running example](../#/running-example)): _workflows_ to extract data from candidates' documents, an _agent_ to answer the committee's questions, all _coded_ with a coding agent |

{{% fragment %}}

### Twist

- One team's (1) is another team's (3)
    + _Claude Code_ is a __tool__ for its users (1)...
    + ... and an agentic __product__ for Anthropic (3)

{{% /fragment %}}

---

{{< slide id="language-to-action" >}}

## From __language__ to __action__

- An LLM produces __text__, not _action_
    + action requires _software_ which _maps_ text onto _operations_
    + e.g. `Book the train to Lisbon` is just text...
    + ... until software maps it onto _search_, _booking_, _payment_, and _confirmation_ steps

- Are LLMs _agents_? Not really, not fully, not __by themselves__
    + they do not _perceive_ nor _act_ on environments directly
    + they do not _persistently_ manage _goals_ and _state_

- In both (2) and (3), the "agent" is mostly the __surrounding software__
    + _agent_ $\approx$ _controller_ + _LLM_ + _tools_ + _memory_ + _policies_

{{% fragment %}}

### _Intelligence_ vs. _autonomy_ vs. _agency_ are __separable__ dimensions (cf. [Floridi, 2025](https://doi.org/10.1007/s13347-025-00858-9))

- How __well__ does it solve problems? (_intelligence_)
- What can it __do__, i.e. what __state__ does it actually _change_? (_agency_)
- Who __controls__ _when_ and _why_ it does it? (_autonomy_)

{{% /fragment %}}

---

## Language is a __weak substrate__ for agency

- Natural language is _expressive_ and _flexible_...
    + useful for _vague_ goals, _exceptions_, _preferences_, and _explanations_
- ... but also _ambiguous_ and _underspecified_
    + _fluent_ text may be plausible but __false__
    + _confident_ text may be __non-executable__
    + e.g. `get approval, then submit` hides _who_ approves, _how_ approval is checked, and _what_ submission changes

{{% fragment %}}

### Hence: LLMs __propose__, software __verifies__

- Treat LLM outputs as __candidate__ artefacts (plans, classifications, explanations)...
- ... to be _checked_ by external components: _validators_, _tests_, _policy checkers_, _humans_
    + cf. the _LLM-Modulo_ framework ([Kambhampati et al., 2024](https://proceedings.mlr.press/v235/kambhampati24a.html))
    + recall the [dual-system](#/dual-system) analogy: fast _intuition_ + slow _checking_

{{% /fragment %}}

{{% /section %}}

---

## What can GenAI do __inside__ software? (dimensions 2–3)

Combine _prompts_, _tools_, _vector stores_, and _agents_ to constrain and govern the behavior of __pre-trained__ (_foundation_) models, in order to:
- __generate__ contents (text, images, code, etc.) for a specific purpose
    * e.g. bring unstructured data into a particular format
    * e.g. produce summaries, reports, highlights
- __interpret__ unstructured data and _grasp information_ from it
    * e.g. extract entities, relations, sentiments
    * e.g. answer questions about a document
- __automate__ data-processing tasks which are _hard to code_ explicitly
    * e.g. the task is ill-defined (`write an evaluation paragraph for each student's work`)
    * e.g. the task requires mining information from unstructured data (`find the parties involved in this contract`)
    * e.g. the task is complex yet too narrow to allow for general purpose coding (`plan a vacation itinerary based on user preferences`)
- __interact__ with users via _natural language_
    * e.g. chatbots, virtual assistants

---

## Let's explain the nomenclature

{{% small "85%" %}}

- __Foundation models__ (FM, always _pre-trained_): large neural-networks trained on massive datasets to learn general skills (e.g. 'understanding' and generating text, images, code), most commonly accessed _as-a-Service_ via API, as provided by third-party companies
    * e.g. GPT (OpenAI), Claude (Anthropic), Gemini (Google), Llama (Meta), Mistral, Qwen (Alibaba), etc.
    * some are _proprietary_ (usable only via the provider's API), others are _open-weight_ (downloadable and runnable locally, cf. [on-premise deployment](../llmaas/#/ollama) and [open models](../governance/#/open-models))

- __Prompts__: carefully _crafted textual inputs_ that guide some FM to produce _desired outputs_
    * prompt __templates__ are prompts with _named placeholders_ to be filled with specific data at runtime
        + e.g. `Write a summary of the following article: {article_text}`

- __Tools__: external _software components_ (e.g. WebAPIs, databases, search engines) that FMs can _ask_ to invoke (the invocation is performed by the surrounding software), to perform specific tasks or retrieve information
    * e.g. a calculator API, a weather API, a database query interface

- __Vector stores__: specialized databases that store and retrieve _high-dimensional vectors_ (embeddings) for the sake of _information retrieval_ via _similarity search_
    * e.g. to support _retrieval-augmented generation_ (RAG)

- __Agents__: software systems that _orchestrate_ the interaction between FMs and tools, enabling dynamic decision-making and task execution based on the context and user input
    * e.g. a chatbot that uses a FM for conversation and invokes a weather API when asked about the weather
    * e.g. an assistant that uses a FM to understand user requests and a database to fetch relevant information

{{% /small %}}

---

{{% section %}}

## What does an AI-powered application include? (pt. 1)

(i.e. a product exploiting GenAI as per dimensions (2) and (3))

1. FM are commonly <u>not</u> produced in-house, but rather _accessed_ via APIs... yet the choice of __what model(s) to use__ is crucial
    * must be available, configured, and most commonly imply _costs_ (per call, per token, etc.)
    * imply the choice of some __client library__, and the related _programmatic interface_
        + e.g. [OpenAI Python SDK](https://github.com/openai/openai-python), [LangChain](https://docs.langchain.com/oss/python/langchain/overview), [Hugging Face `InferenceClient`](https://huggingface.co/docs/huggingface_hub/guides/inference), etc. (or local runtimes, e.g. Ollama, Transformers, cf. [LLM-as-a-Service](../llmaas/#/ollama))

2. A set of __prompt templates__ (text files, or code snippets) that are known to work well for the tasks at hand (cf. [prompting](../prompting/))
    * commonly assessed via semi-automatic _evaluations_ on a _validation set_ of inputs

3. A set of __tools__ that FMs can _ask_ the application to invoke
    * these may be plain _functions_ in the application's code...
    * ... or _software modules_ exposing tools via [MCP](https://modelcontextprotocol.io/docs/getting-started/intro) (__MCP servers__), somewhat similar to ordinary Web services

4. A set of __agents__, implementing the logic to orchestrate the interaction between FMs and tools
    * these are _software modules_, commonly implemented via libraries such as [LangChain](https://docs.langchain.com/oss/python/langchain/overview) or [LlamaIndex](https://developers.llamaindex.ai/python/framework/)

---

## What does an AI-powered application include? (pt. 2)

5. A set of __vector stores__ (if needed), populated with relevant data, and accessible by the agents
    * these are _software modules_, somewhat similar to ordinary DBMS, offering CRUD operations on data chunks _indexed by_ their _embeddings_

6. __Evaluations__ (deterministic scorers + LLM-as-a-Judge) to assess the quality of the outputs produced by the system, and to guide the improvement of prompts, tools, and agents
    * e.g. by comparing the output to a _reference_ answer, and by assigning a score based on some _criterion_

7. A set of __workflows__ (if needed): _code-controlled_ flows (state machines) whose steps call FMs, for procedures that must be _reliable_

8. A set of __skills__ (if needed): packaged _instructions_ and _scripts_ that agents load _on demand_

9. __Governance__ decisions: where models run (cloud vs. on-premise), at which _cost_, and under which _regulations_ (e.g. the AI Act)

---

## Roadmap of this module

| Component | Lecture |
|---|---|
| FMs, as-a-Service or on-premise; client libraries | [LLM-as-a-Service](../llmaas/) (+ [free access](../free-access/)) |
| Prompts, prompt templates, structured outputs | [Prompt engineering](../prompting/) |
| Evaluations | [Validating generative software](../validating/) |
| Tools, MCP servers, agents | [Tools and agents](../agents/) |
| Vector stores | [Retrieval-Augmented Generation](../rag/) |
| Skills | [Agentic skills](../skills/) |
| Workflows, multi-agent systems | [Workflows](../workflows/) |
| Model selection, deployment, regulation | [AI governance](../governance/) |

---

{{< slide id="prompt-patterns" >}}

## Concept: Prompt Patterns

| Technique | Pattern template | Description |
|---|---|---|
| Role playing | <code>You are an expert in <span class="ph">{field}</span> known for <span class="ph">{key adjective}</span>. Help me <span class="ph">{task}</span>.</code> | telling the AI to act as a famous expert or celebrity |
| Style unbundling | <code>Describe the key elements of <span class="ph">{expert}</span>'s style/skill in bullet points.</code> <br> <code>Do <span class="ph">{task}</span> in the following style: <span class="ph">{style}</span>.</code> | describe what you like about a style, rather than copying it directly |
| Emotion prompting | <code>Help me <span class="ph">{task}</span>. Please make sure <span class="ph">{attribute}</span>. This task is very important for my career.</code> | use emotional pressure and persuasion with the AI |
| Few-shot learning | <code>Here are some examples of <span class="ph">{task}</span>. Generate a <span class="ph">{task}</span> for <span class="ph">{new context}</span>.</code> | add examples of the completed task to the prompt |
| Synthetic bootstrap | <code>Generate ten examples of <span class="ph">{examples}</span> for <span class="ph">{context}</span>. Here are the inputs: <span class="ph">{inputs}</span>.</code> <br> <code>Generate <span class="ph">{task}</span> using <span class="ph">{examples}</span>.</code> | use AI to generate good examples of the completed task |

(source: [Lenny's Newsletter](https://www.lennysnewsletter.com/))

- <code><span class="ph">{placeholders}</span></code> are filled with _actual data_ at runtime $\rightarrow$ prompt _templates_ (cf. [prompting](../prompting/#/langchain))

---

## Concept: Structured Outputs

{{< image src="./structured-output.svg" width="100%" max-h="45vh" alt="Structured output, how it works, on the running example: the input is a passport picture plus the prompt 'Extract the ID data from this document'; it is sent together with a schema, the Pydantic model IDDocumentInfo with fields name, nationality, date_of_birth, id_number (str) and expiration_date (date); the LLM fills in the schema and returns JSON (name Mario Rossi, nationality Bananense, date of birth 1985-03-15, ID number BN1234567, expiration date 2034-05-20); the output is validated against the schema, and if invalid the LLM is asked to retry; valid output becomes native objects used in code, databases and APIs" >}}

- Constrain the FM to answer with _data_ (e.g. JSON) matching a given __schema__, rather than free text
    + the output can be _parsed_ and _validated_ by code, then stored or passed to other components
    + e.g. above, extracting ID data from a passport's picture, in the [running example](../#/running-example)
- (more on this in the [prompting](../prompting/#/structured-output) lecture)

---

## Concept: Agents Calling External Tools

{{< image src="./tools.svg" width="100%" max-h="85vh" alt="Sequence diagram: an agent discovers tools via MCP, the LLM requests a tool call, the agent invokes it via MCP, and the result is fed back to the LLM" >}}

---

{{< slide id="mcp-concept" >}}

## Concept: Model Context Protocol (MCP)

{{% small "90%" %}}

{{< image src="./mcp.svg" width="100%" max-h="60vh" alt="Model Context Protocol (MCP) concept">}}

- MCP $\approx$ _standard_ protocol for LLM-based applications to _discover_ and _call_ __external tools__ (cf. [specification](https://modelcontextprotocol.io/specification))
- Allows for _decoupling_ between the agent's logic and the implementation of the tools, thus enabling modularity and interoperability
- Each MCP __server__ exposes its _own_ tools (names, descriptions, input schemas), plus possibly _resources_ (data) and _prompts_ (templates)
- The _host_ application (e.g. Claude Code, or your agent) runs one MCP __client__ per server it connects to
    + optionally, a __gateway__ may _aggregate_ several servers behind a single endpoint

{{% /small %}}

---

{{< slide id="rag-concept" >}}

## Concept: Retrieval-Augmented Generation (RAG)

{{< image src="./rag.svg" width="100%" max-h="80vh" alt="RAG: indexing pipeline (chunking, embedding, vector store) and retrieval-and-generation pipeline (embedding the question, retrieving chunks, enriched prompt, LLM answer)" >}}

---

## Concept: LLM-as-a-Judge

{{< image src="./llm-as-a-judge.svg" width="100%" max-h="60vh" alt="LLM-as-a-Judge concept">}}

- Exploiting an LLM to _evaluate_ the quality of some other LLM's output...
- ... based on some _informal_ __criterion__ (e.g. _relevance_, _accuracy_, _completeness_, etc.)
- ... by comparing the output to some _reference_ (e.g. a human-written checklist)

(more on this in the [validating](../validating/#/llm-as-a-judge) lecture)

---

## Concept: Agentic Skills

{{< image src="../skills/progressive-disclosure.svg" width="100%" max-h="45vh" alt="Progressive disclosure: a skill is a folder (e.g. phd-application-review/ with SKILL.md, scripts, references, assets); level 1, metadata (name and description, about 100 tokens per skill), in the context from startup for all installed skills; level 2, instructions (the SKILL.md body, below 5,000 tokens), loaded upon activation, when the LLM picks the skill; level 3, resources (scripts, references, assets), read only if the instructions require them" >}}

- _Folders_ of __instructions__ (Markdown) and _scripts_, which an agent loads _on demand_, when relevant to the task
    + reusable _procedures_, written by domain experts in natural language
    + only names and descriptions stay in the context, until needed
- (more on this in the [skills](../skills/#/skills-concept) lecture)

---

## Concept: Workflows

{{< image src="../workflows/admission-workflow.svg" width="100%" max-h="45vh" alt="The admission workflow of the running example as a graph: read transcripts (LLM step, one per candidate, in parallel), check eligibility (data step), score letters (LLM step), rank (data step), committee approval (user-input step, the run stops and resumes upon the answer), notify candidates (action step); dashed conditional edges skip to approval if nobody is eligible, and end without sending if the committee says no; the state is saved after each step as a checkpoint" >}}

- The _code_ decides the __flow__ (a state machine, a graph of steps), and FMs fill in the _steps_
    + as opposed to _agents_, where the FM decides what to do next
    + predictable, testable, auditable; less flexible
    + e.g. above, the admission workflow of the [running example](../#/running-example)
- (more on this in the [workflows](../workflows/#/workflows-concept) lecture)

{{% /section %}}

---

{{% section %}}

{{< slide id="genai-workflow" >}}

## The GenAI project lifecycle

(The lifecycle of engineering products as per dimensions (2) and (3).
Similar to the ML lifecycle in the sense that the goal is to process data, but different in many details: e.g. training is _optional_, and commonly _not_ performed in-house, as pre-trained FMs are exploited)

{{< image src="./genai-workflow.svg" width="100%" max-h="40vh" alt="GenAI project lifecycle: scope, select, adapt and align model, application integration" >}}

* there could be __many iterations__ (e.g. for FM selection, and prompt tuning)
* the whole lifecycle may be __re-started__ upon _data changes_, or _task changes_, or new _FM availability_
* the __interplay__ between prompts, models, tasks, and data may need to be _monitored_ and _adjusted_ continuously
* the __data-flow__ between components (agents, FM, tools, vector stores) may need to be _tracked_ for the sake of _debugging_ and _monitoring_

---

## Peculiar activities in a typical GenAI lifecycle

1. __Foundation model selection__: choose the most suitable FM(s) based on task requirements, performance, cost, data protection, and availability
    * implies trying out prompts (even manually) on different models

2. __Prompt engineering__: design, test, and refine prompt templates to elicit the desired responses
    * implies engineering variables, lengths, formats, contents, etc

3. __Evaluations__: establish assertions and metrics to assess FM responses to prompts (attained by instantiating templates over actual data)
    * somewhat similar to _unit tests_ in ordinary software
    * important when automatic, as they allow quick evaluations on prompt/model combinations

4. __Tracking__ the _data-flow_ between components (agents, FM, tools, vector stores) to monitor _costs_, _latency_, and to _debug_ unexpected behaviors
    * also useful for the sake of _auditing_ and _governance_
    * commonly performed via _logging_ and _tracing_ tools, e.g. [LangSmith](https://smith.langchain.com/), or [MLflow](https://mlflow.org/)

---

## Example of GenAI lifecycle (pt. 1)

{{% small "85%" %}}

> Support a PhD admission committee in evaluating applications through a GenAI assistant (our [running example](../#/running-example)), transparently and under the committee's control.

__Scope__

1. __Problem Framing__:
    - _Interpretation_: read candidates' documents (passports and transcripts as _pictures_, presentation letters as _text_)
    - _Automation_: extract structured data (name, age, grades, ...) and score letters against the committee's _rubric_
    - _Content Generation_: draft review reports, outcome letters, and replies to candidates' e-mails
    - _Interaction_: enable committee members to query and validate results through natural language
    - i.e. _workflows_ (dimension 2) for extraction and scoring, plus an _agent_ (dimension 3) for the committee's questions

2. __Data Collection__: candidates' applications (passport, transcript of records, presentation letter); regulations of the PhD programme; previous evaluations (with the committee's scores)

3. __Data Preparation__:
    - devise useful data schemas (e.g. one per document type) & extract relevant data from documents
    - anonymize sensitive info (personal data; candidates' names and nationalities, to reduce bias)
    - segment the regulations by article, and the letters by paragraph

__Select__

4. __Foundation Model Selection__: multi-modal (to read pictures)? multi-lingual? cost constraints? support for tools and structured outputs? where does it run (data protection)?
    * try out candidate prompts on candidate models

{{% /small %}}

---

## Example of GenAI lifecycle (pt. 2)

__Adapt and align__

5. __Vector stores__: embeddings for regulations, letters, previous evaluations, templates
    * choose embedding model and chunking strategy, populate the store, engineer retrieval strategies

6. __Prompt Engineering__: templates for data extraction, letter scoring, report writing, and Q&A
    * role-based system prompts (`You are a member of a PhD admission committee…`), placeholders for retrieved chunks, iterate on manual tests

7. __Evaluations__: the candidates' documents (with the expected data and the committee's scores) as test set
    * exact checks on extracted data; [LLM-as-a-judge](../validating/#/llm-as-a-judge) on reports (e.g. is every claim backed by a document?)
    * re-run at every change of prompts or models

__Application integration__

8. __Tools__: read applications, look up regulations, query the candidates' database, send e-mails (upon approval)
    * rankings are computed by _deterministic_ code out of the (validated) data and scores: the LLM _proposes_, software _verifies_

9. __Workflow__ + __Agent__:
    * _workflow_: extract data $\rightarrow$ validate $\rightarrow$ score $\rightarrow$ generate review report
    * _agent_: answers the committee's questions, orchestrating RAG and tool invocations

10. __Tracking__ & __Oversight__:
    * log prompts, retrieved chunks, tool calls, and scores, for traceability and auditing
    * the system _proposes_, the committee _decides_ (and signs off); comply with GDPR and the AI Act (admission is a _high-risk_ use, cf. [governance](../governance/#/regulation))

{{% /section %}}

---

{{% section %}}

{{< slide id="check-your-understanding" >}}

{{% import path="reusable/check-your-understanding.md" %}}

---

## Check your understanding (1/4)

### Foundations

{{% small "80%" %}}

1. [_notions, theoretical_] What is generative AI? How are foundation models, large language models, and multimodal models related?

2. [_notions, theoretical_] How does an LLM generate text? What roles do tokens, context, and temperature play?

3. [_reasoning, theoretical_] How does the training of a foundation model affect what it can and cannot do? Why might it perform poorly on recent or uncommon information?

{{% /small %}}

---

## Check your understanding (2/4)

### Foundations

{{% small "80%" %}}

4. [_reasoning, theoretical_] If a chatbot remembers what you told it, has it learned something? Discuss the possible meanings of “learning” in this case.

5. [_reasoning, theoretical_] Why can an LLM produce a convincing but incorrect answer? Would making its output deterministic solve the problem?

6. [_reasoning, theoretical_] What are the benefits and limitations of combining language-based reasoning with symbolic computation? How does this relate to the distinction between intuitive and deliberate thinking?

{{% /small %}}

---

## Check your understanding (3/4)

### Generative AI and software

{{% small "80%" %}}

7. [_know-how, practical_] What kinds of interfaces to generative AI systems are available? Choose examples of existing applications and explain what tasks you would use them for.

8. [_reasoning, practical_] What is the difference between a language model and an application built around it? Using an application you know, discuss which capabilities require more than text generation.

9. [_reasoning, theoretical_] How can generative AI be used in software engineering? Distinguish its use in developing a product from its use within the product, either as a step of a developer-controlled flow or as an agent deciding the flow. Why are intelligence, autonomy, and agency separate dimensions of such systems?

{{% /small %}}

---

## Check your understanding (4/4)

### Generative AI and software

{{% small "80%" %}}

10. [_know-how, theoretical_] Give an example of a task for which generative AI is useful and another for which ordinary software is preferable. What makes the difference?

11. [_reasoning, theoretical_] Can an AI-text detector establish whether a student wrote an assignment? What would make its result convincing or unconvincing evidence?

12. [_notions, theoretical_] What activities does engineering a generative AI application involve? How does its lifecycle differ from that of ordinary software and of classic machine-learning projects?

{{% /small %}}

{{% /section %}}

---

{{% import path="reusable/back.md" %}}
