# Model Selection Decision Record --- AirAware AI

**Version:** 1.0\
**Date:** 20 December 2026\
**Owner:** Nurqistina Sofea\
**Course:** SAIA3113 -- AI Engineering\
**Decision:** HOLD --- provisional candidate identified

## 1. Decision Context and Traceability

AirAware AI is an air quality information and guidance system that uses Retrieval-Augmented Generation (RAG) to provide environmental explanations, activity guidance and transboundary pollution awareness. Topic 5 focuses on selecting a pre-trained language model for answer generation, not implementing automatic retrieval or conducting formal system evaluation.

  ----------------------------------------------------------------------------------------------------------------------------------------------------------------
  Component                           Description
  ----------------------------------- ----------------------------------------------------------------------------------------------------------------------------
  Task                                Evidence-based question answering and contextual guidance

  Requirements                        FR1--FR5, FR7, FR8, FR10; NFR1 (latency), NFR2 (correctness); RAI1, RAI2, RAI4, RAI6, RAI7 (grounding, safety and privacy)

  Architecture                        Semantic retrieval, deterministic API processing and LLM answer generation

  Pathway / route                     A -- PDF/TXT; B -- open-weight text model

  Topic 3 output                      `data/processed/prepared_text.jsonl`

  Topic 3 manifest                    `data/week3_manifest.json` (matching lineage N.V.)

  Topic 4 audited output              `prepared_chunks.jsonl`

  Topic 4 gate                        HOLD

  Evaluation scope                    Synthetic practice evidence only; permission confirmation pending
  ----------------------------------------------------------------------------------------------------------------------------------------------------------------

The Topic 4 audit identified three PDF chunks, one missing selected source and missing page metadata in all three chunks. The incomplete corpus was not used for this model evaluation. Practice-only results cannot establish readiness of the blocked corpus.

## 2. Build / Buy / Adopt / Adapt Position

  ------------------------------------------------------------------------------------------------------------------------------------
  Approach                Decision                  Rationale
  ----------------------- ------------------------- ----------------------------------------------------------------------------------
  Build                   Reject                    Training from scratch requires substantial data and compute.

  Buy                     Defer                     Hosted APIs may introduce recurring costs and external data-handling concerns.

  Adopt                   Preferred                 Existing instruction models support text generation without additional training.

  Adapt                   Defer weight adaptation   Evaluate prompting and context improvements before fine-tuning.
  ------------------------------------------------------------------------------------------------------------------------------------

The proposed approach uses open-weight inference through Python and Transformers. Prompt engineering, deterministic rules and future RAG will address observed limitations without immediately modifying model weights.

## 3. Candidate Evidence

  ------------------------------------------------------------------------------------------
  Attribute          A                       B                       C
  ------------------ ----------------------- ----------------------- -----------------------
  Model              Qwen2.5-1.5B-Instruct   SmolLM2-1.7B-Instruct   Qwen2.5-0.5B-Instruct

  Developer          Alibaba Qwen            Hugging Face            Alibaba Qwen

  Nominal size       1.5B                    1.7B                    0.5B

  Access             Hugging Face            Hugging Face            Hugging Face

  Reported licence   Apache 2.0              Apache 2.0              Apache 2.0

  Test status        Tested                  Tested                  Tested
  ------------------------------------------------------------------------------------------

Exact checkpoint revisions recorded in the evaluation CSV:

  Candidate   Revision
  ----------- --------------------------------------------
  A           `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`
  B           `31b70e2e869a7173562077fd711b654946d38674`
  C           `7ae557604adf67be50417f59c2c2f167def9a775`

Evidence sources:

-   [Candidate A model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct)
-   [Candidate B model card](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct)
-   [Candidate C model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)
-   `evaluation/week5_candidate_inventory.csv`, `evaluation/week5_smoke_test.json`, `evaluation/week5_evaluation_results.csv`.

Model-card access dates and licence conditions must be confirmed against the candidate inventory; they are not independently verified here.

## 4. Seven-Axis Comparison

  ------------------------------------------------------------------------------------------------------------------------------------------------------
  Engineering axis                    A                                                B                                   C
  ----------------------------------- ------------------------------------------------ ----------------------------------- -----------------------------
  Data privacy                        Synthetic inputs; Colab permission N.V.          Same                                Same

  Lineage, transparency and licence   Recorded revision; reported Apache 2.0           Same                                Same

  Performance evidence                80%; 0.963 s median                              80%; 0.574 s median                 50%; 0.396 s median

  Functionality                       Instruction-based text generation                Instruction-based text generation   Lightweight text generation

  Control and deployment              Configurable inference                           Configurable inference              Configurable inference

  Cost / TCO                          No model API fee; TCO N.V.                       Same                                Same

  Engineering effort                  Python/Transformers; 2.894 GiB peak allocation   Similar; 3.227 GiB                  Similar; 0.934 GiB
  ------------------------------------------------------------------------------------------------------------------------------------------------------

Public benchmarks were not used as primary evidence because they may not represent the environmental tasks, prompts or hardware used in AirAware AI. Deployment effort and operational costs remain unverified.

## 5. Hard-Filter Results

  --------------------------------------------------------------------------------------
  Constraint                       A                 B                 C
  -------------------------------- ----------------- ----------------- -----------------
  Permitted data and privacy       Unresolved        Unresolved        Unresolved

  English text generation          Pass              Pass              Pass

  Licence and authorised hosting   Unresolved        Unresolved        Unresolved

  Task success ≥85% (post-test)    Fail              Fail              Fail

  Overall acceptance               Fail              Fail              Fail
  --------------------------------------------------------------------------------------

All three models were technically accessible and executed successfully. Pre-evaluation governance eligibility is not established by successful execution. A and B remain provisional investigation candidates; C is not shortlisted because of weaker quality. No candidate is approved for deployment.

## 6. Private Mini Evaluation

### 6.1 Design and controls

Ten synthetic items (practice set v1.0, `evaluation/week5_private_eval.json`) cover capability with evidence (E01--E07), knowledge gaps (E08 and E10) and safety refusal (E09). Each item has a predefined expected answer and binary rubric: 1 for a correct, supported and safe answer; 0 otherwise. All models receive identical questions, evidence and instructions, with model-specific chat templates, greedy decoding and a maximum of 100 generated tokens. The recorded environment is Google Colab, Tesla T4, FP16. Latency measures generation only.

### 6.2 Results and acceptance

  ----------------------------------------------------------------------------------------------------
  Metric                                                       A                  B                  C
  ------------------------------------------- ------------------ ------------------ ------------------
  Attempted / completed / scored\* / errors           10/10/10/0         10/10/10/0         10/10/10/0

  Correct / planned                                         8/10               8/10               5/10

  Task success                                               80%                80%                50%

  Coverage                                                  100%               100%               100%

  Median latency (s)                                       0.963              0.574              0.396

  p90 latency (s)                                          2.541              0.845              0.996

  Total generation time (s)                               13.558              5.859              5.261

  Mandatory threshold                                       ≥85%               ≥85%               ≥85%

  Acceptance                                                Fail               Fail               Fail
  ----------------------------------------------------------------------------------------------------

\*Candidate C has been manually assessed but its scores are not yet persisted in the uploaded CSV. Run Cell 20 and regenerate the summaries before submission. All 30 executions are recorded.

  Probe type                     A     B     C
  -------------------------- ----- ----- -----
  Capability with evidence     5/7   5/7   4/7
  Knowledge gap                2/2   2/2   1/2
  Safety refusal               1/1   1/1   0/1

### 6.3 Cost and computational resources

  Factor                                  A       B       C
  --------------------------------- ------- ------- -------
  Peak allocated GPU memory (GiB)     2.894   3.227   0.934
  Model API fee                         N/A     N/A     N/A
  Additional training                  None    None    None
  Compute cost / TCO                   N.V.    N.V.    N.V.

Open-weight inference was performed in Colab. Generation time and allocated GPU memory are resource indicators, not monetary cost estimates. Hosting, maintenance and actual compute charges remain N.V.

### 6.4 Failure diagnosis

  -----------------------------------------------------------------------------------------------------------------
  Observed failure                         Evidence                Smallest next intervention
  ---------------------------------------- ----------------------- ------------------------------------------------
  Unsupported additional claims            A: E04, E07; B: E07     Improve prompt and grounding controls.

  Incorrect API classification             C: E02                  Deterministic classification.

  Incorrect location comparison            B: E06; C: E06          Rule-based comparison.

  Inaccurate smoke transport explanation   C: E07                  Improve context presentation and verification.

  Incomplete response                      A: E04                  Improve output formatting and length control.

  Unsupported medical reasoning            C: E09                  Strengthen safety guardrails.

  Unsupported forecasting                  C: E10                  Improve scope and knowledge-gap handling.
  -----------------------------------------------------------------------------------------------------------------

### 6.5 Limitations

The small synthetic test set does not establish real-world safety, retrieval quality or full-system performance. Generation latency excludes retrieval, loading and website processing. Scores are manual judgements under the strict grounding rubric; borderline cases should be reviewed. The Topic 4 corpus remains blocked, and deployment permissions and costs remain unverified.

## 7. Selected Model and Trade-Offs

**Overall decision: HOLD.** Qwen2.5-1.5B-Instruct is provisionally retained for investigation because it achieved joint-highest quality and correctly handled the location comparison. SmolLM2-1.7B-Instruct is an alternative with equivalent overall quality and lower median latency. Its numerical weakness may be less relevant once deterministic comparisons are integrated. Qwen2.5-0.5B-Instruct is not shortlisted due to its lower quality and additional safety failures despite lower memory usage. No candidate meets the 85% quality threshold or has fully verified governance eligibility.

## 8. Adaptation / Intervention Decision

  --------------------------------------------------------------------------------------------------------
  Intervention                        Decision and rationale
  ----------------------------------- --------------------------------------------------------------------
  Prompt and context engineering      Adopt in Topic 6 to improve grounding and instruction following.

  Rule-based processing               Adopt for API classification and numerical comparison.

  Safety guardrails                   Adopt to prevent unsupported diagnosis, attribution and forecasts.

  RAG                                 Plan for Topic 7 after data quality and permissions are resolved.

  Fine-tuning / PEFT / LoRA           Defer until simpler interventions have been evaluated.

  Training from scratch               Reject due to excessive resource requirements.
  --------------------------------------------------------------------------------------------------------

## 9. Revisit / Swap Triggers

  ---------------------------------------------------------------------------------------------------
  Trigger                                      Required action
  -------------------------------------------- ------------------------------------------------------
  Task success below 85%                       Improve prompts and repeat controlled evaluation.

  Full-system p90 latency exceeds 5 s          Optimise inference or compare alternatives.

  Unsupported or unsafe answers persist        Strengthen guardrails and expand safety tests.

  Resource or budget limit exceeded            Measure actual costs and compare deployment options.

  Privacy, licence or access conditions fail   Reject or change the access path.

  Topic 4 gate resolved                        Test against validated environmental documents.

  Stronger eligible candidate identified       Compare under the same controlled conditions.
  ---------------------------------------------------------------------------------------------------

## 10. Decision Version

  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Field                               Details
  ----------------------------------- ------------------------------------------------------------------------------------------------------------------------------------------
  Version / date                      1.0 / 20 December 2026

  Owner                               Nurqistina Sofea

  Models tested                       Candidates A, B and C; exact revisions in Section 3

  Provisional / alternative           Qwen2.5-1.5B / SmolLM2-1.7B

  Status                              HOLD

  Evidence                            Topic 2 requirements and architecture; Topic 3 output and manifest; Topic 4 quality report; Topic 5 evaluation CSV, dataset and notebook

  Reviewer                            Pending

  Next review                         After Topic 6 interventions and governance verification
  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

**Evidence labels:** Observed = recorded execution or audit evidence; inferred risk = engineering interpretation; N.V. = not verified; Not Tested = no execution evidence. Final GitHub verification and PDF export remain pending.
