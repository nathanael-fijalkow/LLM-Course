// The map of post-training methods: a DAG of questions whose sinks are methods.
//
// A question has answers; each answer leads to another question or to a method, and may add
// tags (properties of the recipe, shown as the path grows) and a component (the source of the
// reward, for instance, which several methods share). Several answers lead to the same node:
// the questions on the reward, the use of a scorer and the RL update are shared by many paths.
//
// Text is formal, in simple English. Math is LaTeX between $...$, typeset with KaTeX.
// The slide anchors refer to slides/05_post_training.html.

namespace MapData {
  export interface Ref {
    label: string;
    url: string;
  }

  export interface Answer {
    id: string;
    label: string;
    hint?: string;
    to: string;
    tags?: string[];
    component?: string;
  }

  export interface Question {
    id: string;
    short: string;
    text: string;
    help: string;
    answers: Answer[];
  }

  export type Family = "labels" | "teacher" | "prefs" | "rl" | "self" | "inference";

  // How LoRA behaves for the method: in SFT, it learns less and forgets less; in RL, rank 1 is
  // often enough; with a reference model, the reference comes for free.
  export type LoraKind = "sft" | "rl" | "pref" | "distill" | "none";

  export interface Method {
    id: string;
    name: string;
    short: string;
    family: Family;
    summary: string;
    formula?: string;
    points: string[];
    models: string;
    profile: { signal: string; data: string; answers: string; grain: string };
    slide: string;
    refs: Ref[];
    lora: LoraKind;
    // For the filters of the compare view: when the training data is produced, and whether the
    // signal gives a target at every token (dense) or one score per answer or pair (sparse).
    axes: { data: "offline" | "online" | "both" | "none"; dense: boolean };
    // The typical path to the method, as answer ids from the root, when the shortest one is not.
    path?: string;
  }

  export interface Component {
    id: string;
    name: string;
    short: string;
    summary: string;
    formula?: string;
    search: string;
    grain?: string;
    slide: string;
    refs: Ref[];
  }

  export interface Recipe {
    when: string[]; // answer keys "question.answer", or "method:<id>"
    text: string;
  }

  const ax = (id: string) => `https://www.alphaxiv.org/abs/${id}`;

  // ------------------------------------------------------------------ questions

  export const root = "signal";

  export const questions: Question[] = [
    {
      id: "signal",
      short: "What is the signal?",
      text: "What tells you that an answer is good?",
      help:
        "The first divide of post-training. A **label** says what to write. A **reward** says how good an answer is, and can be computed on the answers of the model itself, mistakes included.",
      answers: [
        {
          id: "labels",
          label: "Examples of good answers",
          hint: "Labels: demonstrations, reference solutions, the outputs of a stronger model.",
          to: "source",
          tags: ["labels"],
        },
        {
          id: "reward",
          label: "A judgement on answers",
          hint: "A reward: a program that checks, a comparison of two answers, a rating, a judge.",
          to: "scorer",
          tags: ["reward"],
        },
        {
          id: "none",
          label: "Nothing: only the prompts",
          hint: "No answers and no judge: the signal must come from the model itself.",
          to: "noLabel",
          tags: ["no label"],
        },
      ],
    },
    {
      id: "source",
      short: "Who wrote them?",
      text: "Who wrote the good answers?",
      help:
        "Answers written by someone else are **off-policy**: the model learns from text that it would not have produced. A stronger model can give more than its text.",
      answers: [
        {
          id: "humans",
          label: "Humans, or an existing dataset",
          hint: "Demonstrations, worked solutions, curated instructions.",
          to: "examplesUse",
        },
        {
          id: "teacher",
          label: "A stronger model",
          hint: "A teacher: a larger model, often of the same family.",
          to: "teacher",
          tags: ["teacher"],
        },
        {
          id: "own",
          label: "My own model, keeping the answers that pass a check",
          hint: "The check is then a reward: this is reinforcement learning in disguise.",
          to: "scorer",
          tags: ["reward"],
        },
      ],
    },
    {
      id: "examplesUse",
      short: "Imitate or attempt?",
      text: "Does the model train on the examples themselves, or on its own attempts?",
      help:
        "Training on the examples is supervised fine-tuning: offline and off-policy. Training on its own attempts, graded by the same model when it reads the example, is on-policy, and forgets less of what the model knew.",
      answers: [
        {
          id: "imitate",
          label: "On the examples: a fixed dataset",
          hint: "Maximise the likelihood of the examples.",
          to: "sft",
          tags: ["offline", "off-policy"],
        },
        {
          id: "attempt",
          label: "On its own attempts, with the example as a hint for the grader",
          hint: "The model, given the example, scores every token of the attempt made without it.",
          to: "selfTeacher",
          tags: ["online", "on-policy"],
        },
      ],
    },
    {
      id: "teacher",
      short: "Text or probabilities?",
      text: "What does the teacher give you?",
      help:
        "Text is enough for supervised fine-tuning. The next-token probabilities carry much more information, but need access to the logits of the teacher and the same tokenizer.",
      answers: [
        {
          id: "text",
          label: "Its answers, as text",
          hint: "For instance through an API.",
          to: "seqkd",
          tags: ["offline", "off-policy"],
        },
        {
          id: "probs",
          label: "Its next-token probabilities",
          hint: "Open weights, same tokenizer: a distribution over the vocabulary at every position.",
          to: "kdData",
          tags: ["dense"],
        },
      ],
    },
    {
      id: "kdData",
      short: "On whose answers?",
      text: "On which answers does the teacher give its probabilities?",
      help:
        "On fixed answers, the student minimises the **forward** KL from the teacher: it must cover everything the teacher finds plausible. On its own samples, it minimises the **reverse** KL: it must avoid what the teacher would not say.",
      answers: [
        {
          id: "fixed",
          label: "Fixed answers: a dataset, or the teacher's own answers",
          to: "kd",
          tags: ["offline", "off-policy"],
        },
        {
          id: "student",
          label: "The student's own samples",
          to: "opd",
          tags: ["online", "on-policy"],
        },
      ],
    },
    {
      id: "selfTeacher",
      short: "What does the teacher see?",
      text: "The model grades its own attempt. What extra information does it see as a teacher?",
      help:
        "A model often **reads** a solution better than it **finds** one. The same model, with the information in its context, gives a target distribution for every token of the attempt made without it.",
      answers: [
        {
          id: "demo",
          label: "A demonstration of the task",
          hint: "Replaces SFT.",
          to: "sdft",
        },
        {
          id: "solution",
          label: "A reference solution of the problem",
          hint: "Replaces RL with a verifiable reward.",
          to: "opsd",
        },
        {
          id: "feedback",
          label: "Feedback on the attempt: an error message, a failed test, a critique",
          hint: "Replaces RL with a pass or fail reward.",
          to: "sdpo",
        },
      ],
    },
    {
      id: "scorer",
      short: "What computes the score?",
      text: "What computes the score of an answer?",
      help:
        "The algorithms change less than the rewards: PPO and GRPO work with any of them, and most of the progress since 2024 has come from new sources of reward.",
      answers: [
        {
          id: "program",
          label: "A program that checks the answer",
          hint: "Math with a known result, code with unit tests, puzzles: a verifiable reward.",
          to: "verifierOut",
          tags: ["verifiable"],
        },
        {
          id: "compare",
          label: "People or a model, comparing two answers",
          hint: "Preferences: which of the two answers is better?",
          to: "prefWho",
          tags: ["preferences"],
        },
        {
          id: "rubric",
          label: "A judge model, checking written criteria",
          hint: "A rubric per prompt, for tasks without a verifier: medical advice, writing.",
          to: "useScore",
          tags: ["judge"],
          component: "rubric",
        },
        {
          id: "thumbs",
          label: "A fixed set of answers, each rated good or bad",
          hint: "Thumbs up and thumbs down, as in chat interfaces.",
          to: "kto",
          tags: ["offline", "off-policy"],
        },
      ],
    },
    {
      id: "verifierOut",
      short: "Pass/fail or feedback?",
      text: "What does the check return?",
      help:
        "A pass or a fail is one bit for a whole answer of thousands of tokens. An error message says where and why the answer failed.",
      answers: [
        {
          id: "bit",
          label: "Pass or fail",
          hint: "Is the final answer equal to the known one? Do the tests pass?",
          to: "stepCredit",
        },
        {
          id: "message",
          label: "An explanation of the failure",
          hint: "A compiler error, a failed test with its output.",
          to: "sdpo",
          tags: ["online", "on-policy", "dense"],
        },
      ],
    },
    {
      id: "stepCredit",
      short: "Per answer or per step?",
      text: "Do you score the whole answer, or each step of the reasoning?",
      help:
        "An outcome reward rewards a correct answer reached by wrong reasoning, and does not say where a wrong answer went wrong. A process reward scores each step, but steps are hard to delimit and to label, and a learned scorer can be hacked.",
      answers: [
        {
          id: "outcome",
          label: "The whole answer: an outcome reward",
          to: "confidence",
        },
        {
          id: "process",
          label: "Each step: a process reward model (PRM)",
          hint: "Trained on human labels of steps, or on rollouts from each step.",
          to: "useScore",
          tags: ["per step"],
          component: "prm",
        },
      ],
    },
    {
      id: "confidence",
      short: "Confidence too?",
      text: "Must the model also tell you how sure it is?",
      help:
        "With the reward $\\mathbb{1}[\\text{correct}]$, answering is worth $p$ and saying \"I don't know\" is worth $0$: the model learns to **guess with confidence**.",
      answers: [
        {
          id: "answer",
          label: "No: only the answer is graded",
          to: "useScore",
          component: "rlvr",
        },
        {
          id: "conf",
          label: "Yes: it states a confidence, scored by a proper scoring rule",
          hint: "Free text, followed by a probability of being right.",
          to: "useScore",
          tags: ["calibrated"],
          component: "rlcr",
        },
        {
          id: "options",
          label: "Yes, and the answer is a choice among a few options",
          hint: "A decision inside software: a label, a score, an action.",
          to: "decision",
          tags: ["calibrated"],
        },
      ],
    },
    {
      id: "prefWho",
      short: "Who compares?",
      text: "Who compares the two answers?",
      help:
        "Comparing two answers is easier than writing the ideal one, and more reliable: annotators disagree on the ideal answer, but agree more often on the better of two.",
      answers: [
        {
          id: "humans",
          label: "Human annotators",
          hint: "Tens to hundreds of thousands of comparisons.",
          to: "prefUse",
          component: "humanPrefs",
        },
        {
          id: "ai",
          label: "A model, following written principles",
          hint: "A constitution: human effort moves to writing the principles.",
          to: "prefUse",
          component: "aiPrefs",
        },
      ],
    },
    {
      id: "prefUse",
      short: "Reward model or direct?",
      text: "Do you fit a reward model on the comparisons, or optimise the policy directly on them?",
      help:
        "A reward model scores any new answer, so it supports online RL, at the price of reward hacking. DPO shows that the policy itself defines an implicit reward, $\\beta \\log \\frac{\\pi_\\theta(y \\mid x)}{\\pi_\\text{ref}(y \\mid x)}$.",
      answers: [
        {
          id: "rm",
          label: "Fit a reward model, then optimise against it",
          to: "useScore",
          tags: ["reward model"],
          component: "rewardModel",
        },
        {
          id: "direct",
          label: "Optimise the policy directly on the pairs",
          hint: "No reward model.",
          to: "pairsRegime",
        },
      ],
    },
    {
      id: "pairsRegime",
      short: "Fixed or fresh pairs?",
      text: "Is the set of pairs fixed, or regenerated during training?",
      help:
        "Pairs collected once, on the answers of an older model, are offline and off-policy. Regenerating pairs from the current policy needs a judge or a reward model to label them during training.",
      answers: [
        {
          id: "fixed",
          label: "Fixed: collected once",
          to: "refModel",
          tags: ["offline", "off-policy"],
        },
        {
          id: "fresh",
          label: "Regenerated from the current policy, labelled by a judge",
          to: "onlineDpo",
          tags: ["online", "on-policy"],
        },
      ],
    },
    {
      id: "refModel",
      short: "Reference model?",
      text: "Do you keep a frozen reference model during training?",
      help:
        "The reference anchors the policy, as the KL penalty does in RLHF. Dropping it saves memory and compute; another regularisation takes its place.",
      answers: [
        {
          id: "yes",
          label: "Yes: keep the reference",
          to: "dpo",
        },
        {
          id: "no",
          label: "No: train without it",
          to: "refFree",
        },
      ],
    },
    {
      id: "noLabel",
      short: "Signal from the model?",
      text: "How do you get a signal from the model alone?",
      help:
        "These signals sharpen the model towards its own most frequent or most confident answers. They help when its mode is already right, and reinforce its mistakes otherwise.",
      answers: [
        {
          id: "vote",
          label: "Agreement: the majority answer of a group serves as the label",
          to: "useScore",
          tags: ["self-reward"],
          component: "ttrl",
        },
        {
          id: "certainty",
          label: "Confidence: the model's certainty in its own tokens",
          to: "useScore",
          tags: ["self-reward"],
          component: "intuitor",
        },
      ],
    },
    {
      id: "useScore",
      short: "Train or search?",
      text: "Do you use the score to train the model, or to choose among its answers at inference?",
      help:
        "The same scorer serves both purposes. Training changes the weights once; search spends compute at every query, and needs no training at all.",
      answers: [
        {
          id: "train",
          label: "To train: reinforcement learning",
          hint: "The model learns from its own answers, scored during training.",
          to: "update",
          tags: ["online", "on-policy"],
        },
        {
          id: "search",
          label: "To choose at inference: test-time compute",
          hint: "Sample several answers and keep the best one.",
          to: "testTime",
          tags: ["no training"],
        },
      ],
    },
    {
      id: "update",
      short: "Which update?",
      text: "How do you turn the scores into an update of the weights?",
      help:
        "The policy gradient makes each sampled answer more likely in proportion to its **advantage**, the reward minus a baseline: a weighted SFT on the model's own answers. The methods differ in the baseline.",
      answers: [
        {
          id: "filter",
          label: "Keep the best answers and fine-tune on them",
          hint: "No negative signal; simple and stable.",
          to: "rft",
        },
        {
          id: "value",
          label: "Policy gradient, with a learned value model as baseline",
          hint: "One baseline per token, from a second network as large as the policy.",
          to: "ppo",
        },
        {
          id: "group",
          label: "Policy gradient, with a group of answers per prompt as baseline",
          hint: "No value model; several answers per prompt.",
          to: "groupKind",
        },
      ],
    },
    {
      id: "groupKind",
      short: "Weight of hard prompts?",
      text: "How much should a prompt that is rarely solved weigh?",
      help:
        "With a binary reward, a prompt solved with probability $p$ gets the weight $1$ in REINFORCE, about $1/\\sqrt{p(1-p)}$ in GRPO, and $1/p$ in maximum likelihood: $\\nabla_\\theta \\log p = \\nabla_\\theta p \\,/\\, p$.",
      answers: [
        {
          id: "std",
          label: "Normalise by the mean and the standard deviation of the group",
          hint: "The standard choice, with many variants.",
          to: "grpo",
        },
        {
          id: "ml",
          label: "Close to maximum likelihood: hard prompts weigh more",
          hint: "Binary rewards; improves pass@k.",
          to: "maxrl",
        },
      ],
    },
  ];

  // ------------------------------------------------------------------ methods (the sinks)

  export const methods: Method[] = [
    {
      id: "sft",
      name: "Supervised fine-tuning (SFT)",
      short: "SFT",
      family: "labels",
      summary:
        "Maximise the likelihood of the target answers, with the loss on the answer tokens only.",
      formula: "\\mathcal{L}_{\\text{SFT}} = -\\sum_t \\log \\pi_\\theta(y_t \\mid x, y_{<t})",
      points: [
        "The first stage of every pipeline: the chat format, the tone, following instructions.",
        "Minimises the forward KL from the data to the model, so the model must cover every answer of the data.",
        "It cannot do better than its labels, has no negative signal, and trains on prefixes written by others (exposure bias).",
      ],
      models: "the policy",
      profile: { signal: "target answers", data: "offline", answers: "off-policy: written by others", grain: "a target at every token" },
      slide: "supervised-fine-tuning-sft",
      refs: [{ label: "InstructGPT (Ouyang et al., 2022)", url: ax("2203.02155") }],
      lora: "sft",
      axes: { data: "offline", dense: true },
    },
    {
      id: "seqkd",
      name: "Distillation by SFT on the teacher's answers",
      short: "SFT on teacher answers",
      family: "teacher",
      summary: "Sample answers from the teacher, then fine-tune the student on them, as on human demonstrations.",
      points: [
        "Only the text of the teacher is needed, so it works through an API.",
        "Small Qwen and Llama models fine-tuned on 800,000 reasoning traces of DeepSeek R1 beat much larger models in math.",
        "Off-policy: the student imitates a distribution that it may not be able to represent, and its errors compound on long answers.",
      ],
      models: "the student",
      profile: { signal: "the teacher's answers", data: "offline", answers: "off-policy: written by the teacher", grain: "a target at every token" },
      slide: "labels-as-distributions-knowledge-distillation",
      refs: [{ label: "DeepSeek R1 (2025)", url: ax("2501.12948") }],
      lora: "sft",
      axes: { data: "offline", dense: true },
    },
    {
      id: "kd",
      name: "Knowledge distillation",
      short: "Knowledge distillation",
      family: "teacher",
      summary: "At each position, the student matches the distribution of the teacher over the whole vocabulary.",
      formula:
        "\\mathcal{L}_{\\text{KD}} = \\sum_t \\mathrm{KL}\\big(p_T(\\cdot \\mid x, y_{<t}) \\,\\|\\, p_\\theta(\\cdot \\mid x, y_{<t})\\big)",
      points: [
        "A distribution carries much more information than a single sampled token, including which mistakes are reasonable.",
        "Needs the logits of the teacher and the same tokenizer, so it is used within a model family.",
        "DistilBERT (2019), Gemma 2 (2024), Llama 3.2 1B and 3B (2024).",
      ],
      models: "the student and the teacher",
      profile: { signal: "the teacher's distributions", data: "offline", answers: "off-policy", grain: "a distribution at every token" },
      slide: "labels-as-distributions-knowledge-distillation",
      refs: [
        { label: "Hinton et al., 2015", url: ax("1503.02531") },
        { label: "DistilBERT (2019)", url: ax("1910.01108") },
        { label: "Gemma 2 (2024)", url: ax("2408.00118") },
      ],
      lora: "distill",
      axes: { data: "offline", dense: true },
    },
    {
      id: "opd",
      name: "On-policy distillation",
      short: "On-policy distillation",
      family: "teacher",
      summary:
        "The student samples an answer, and the teacher scores each of its tokens. Minimising the sum of the scores is minimising the reverse KL from the student to the teacher.",
      formula: "r_t = \\log \\pi_T(y_t \\mid x, y_{<t}) - \\log \\pi_\\theta(y_t \\mid x, y_{<t})",
      points: [
        "The dense signal of distillation, on the distribution of RL: the student's own answers.",
        "Mode-seeking: the student avoids what the teacher would not say, which suits a small student.",
        "Qwen3-8B: 74.4 on AIME 2024 with on-policy distillation, against 67.6 with RL, for a tenth of the GPU hours.",
      ],
      models: "the student and the teacher",
      profile: { signal: "the teacher's log-probabilities", data: "online", answers: "on-policy", grain: "a reward at every token" },
      slide: "on-policy-distillation",
      refs: [
        { label: "GKD (Agarwal et al., 2024)", url: ax("2306.13649") },
        { label: "MiniLLM (Gu et al., 2024)", url: ax("2306.08543") },
        { label: "Qwen3 (2025)", url: ax("2505.09388") },
        { label: "Thinking Machines (Lu et al., 2025)", url: "https://thinkingmachines.ai/blog/on-policy-distillation/" },
      ],
      lora: "rl",
      axes: { data: "online", dense: true },
    },
    {
      id: "sdft",
      name: "SDFT: self-distillation fine-tuning",
      short: "SDFT",
      family: "self",
      summary:
        "Learn from demonstrations on-policy: the teacher is the model with a demonstration in its context, and it grades the tokens of the attempt that the student made without it.",
      points: [
        "Learns new skills and new facts like SFT, with much less forgetting of the old ones.",
        "The model is asked to write what it would write after seeing the demonstration: a smaller move than copying its exact tokens.",
        "Relies on in-context learning, so it works better with larger models.",
      ],
      models: "one model, in two roles",
      profile: { signal: "demonstrations, read by the model", data: "online", answers: "on-policy", grain: "a distribution at every token" },
      slide: "sdft-and-sdpo",
      refs: [{ label: "Shenfeld et al., 2026", url: ax("2601.19897") }],
      lora: "rl",
      axes: { data: "online", dense: true },
    },
    {
      id: "opsd",
      name: "OPSD: on-policy self-distillation",
      short: "OPSD",
      family: "self",
      summary:
        "The student answers alone; the frozen initial model, given a reference solution, provides the target distribution at every token of the answer.",
      formula:
        "\\frac{1}{|\\hat y|} \\sum_n D\\Big(\\pi_{\\text{ref}}(\\cdot \\mid x, y^\\star, \\hat y_{<n}) \\,\\big\\|\\, \\pi_\\theta(\\cdot \\mid x, \\hat y_{<n})\\Big)",
      points: [
        "Qwen3-1.7B on AIME and HMMT: from 37.1 to 43.4, against 37.7 with GRPO, with one answer of 1,000 tokens per problem instead of 8 of 16,000.",
        "The teacher is frozen, and the per-token terms are clipped: otherwise tokens of style dominate the loss.",
        "Needs a model that understands the reference solution; the gains shrink with the size of the model.",
      ],
      models: "the policy and its frozen initial copy",
      profile: { signal: "reference solutions, read by the model", data: "online", answers: "on-policy", grain: "a distribution at every token" },
      slide: "opsd-on-policy-self-distillation",
      refs: [{ label: "Zhao et al., 2026", url: ax("2601.18734") }],
      lora: "rl",
      axes: { data: "online", dense: true },
    },
    {
      id: "sdpo",
      name: "SDPO: self-distillation from feedback",
      short: "SDPO",
      family: "self",
      summary:
        "RL with rich feedback: the teacher is the model that has read the error message of its own failed attempt, and it gives a target at every token.",
      points: [
        "A scalar reward says that an attempt failed; a compiler error or a failed test says where and why.",
        "When there is no feedback, a successful attempt of the group serves as the teacher's context for the failed ones.",
        "Higher accuracy than GRPO, with much shorter answers.",
      ],
      models: "one model, in two roles",
      profile: { signal: "feedback from the environment, read by the model", data: "online", answers: "on-policy", grain: "a distribution at every token" },
      slide: "sdft-and-sdpo",
      refs: [{ label: "Hübotter et al., 2026", url: ax("2601.20802") }],
      lora: "rl",
      axes: { data: "online", dense: true },
    },
    {
      id: "decision",
      name: "A decision model trained with a proper score",
      short: "Decision model",
      family: "rl",
      summary:
        "When the output is a choice among a few options, the expected reward is an exact sum, and a proper score of the distribution makes the model calibrated.",
      formula: "\\mathbb{E}[r] = \\sum_a \\pi_\\theta(a \\mid s)\\, r(s, a)",
      points: [
        "With the reward $\\mathbb{1}[a = a^*]$, the optimum puts all the mass on the most likely option: overconfident.",
        "With the log score or the Brier score of the distribution, the optimum is the true probability: calibrated.",
        "If the right options are known, use SFT with the cross-entropy, which is the log score. If only the outcome of a decision is observed, it is a contextual bandit, trained with the policy gradient.",
      ],
      models: "an encoder, with one head per question",
      profile: { signal: "known options, or observed outcomes", data: "offline or online", answers: "either", grain: "one decision" },
      slide: "post-training-a-decision-model",
      refs: [
        { label: "Guo et al., 2017 (temperature scaling)", url: ax("1706.04599") },
        { label: "RLCR (Damani et al., 2025)", url: ax("2507.16806") },
      ],
      lora: "sft",
      axes: { data: "both", dense: false },
    },
    {
      id: "onlineDpo",
      name: "Online DPO",
      short: "Online DPO",
      family: "prefs",
      summary:
        "Sample two answers from the current policy, let a judge or a reward model pick the better one, and apply the DPO loss to the fresh pair.",
      points: [
        "The pairs follow the policy as it changes, which fixes the distribution shift of offline DPO.",
        "Needs a labeller during training: a reward model or an AI judge.",
        "On-policy, but with neither a value model nor clipping. Llama 3 was post-trained in rounds of rejection sampling, SFT and DPO.",
      ],
      models: "the policy, the reference and a judge",
      profile: { signal: "preferences of a judge", data: "online", answers: "on-policy", grain: "one comparison per pair" },
      slide: "the-preference-optimization-zoo",
      refs: [
        { label: "Guo et al., 2024", url: ax("2402.04792") },
        { label: "Llama 3 (Dubey et al., 2024)", url: ax("2407.21783") },
      ],
      lora: "pref",
      axes: { data: "online", dense: false },
    },
    {
      id: "dpo",
      name: "Direct preference optimization (DPO)",
      short: "DPO",
      family: "prefs",
      summary:
        "The optimal policy of the KL-penalised objective has a closed form, so the policy defines an implicit reward, fitted on the pairs with the Bradley-Terry loss.",
      formula:
        "\\mathcal{L}_{\\text{DPO}} = -\\log\\sigma\\Big(\\beta \\log\\frac{\\pi_\\theta(y_w \\mid x)}{\\pi_{\\text{ref}}(y_w \\mid x)} - \\beta \\log\\frac{\\pi_\\theta(y_l \\mid x)}{\\pi_{\\text{ref}}(y_l \\mid x)}\\Big)",
      points: [
        "No reward model, no value model, no sampling: two models in memory.",
        "The loss depends only on the margin relative to the reference: the chosen answer may lose probability, as long as the rejected one loses more.",
        "IPO bounds the objective, for preferences that are almost deterministic.",
      ],
      models: "the policy and the frozen reference",
      profile: { signal: "preference pairs", data: "offline", answers: "off-policy", grain: "one comparison per pair" },
      slide: "direct-preference-optimization-dpo",
      refs: [
        { label: "Rafailov et al., 2023", url: ax("2305.18290") },
        { label: "IPO (Azar et al., 2023)", url: ax("2310.12036") },
      ],
      lora: "pref",
      axes: { data: "offline", dense: false },
    },
    {
      id: "refFree",
      name: "Preference optimisation without a reference (SimPO, ORPO)",
      short: "SimPO, ORPO",
      family: "prefs",
      summary:
        "SimPO uses the length-normalised log-probability of an answer as its reward; ORPO adds an odds-ratio penalty to the SFT loss.",
      points: [
        "Saves the memory and the forward passes of the reference model.",
        "Other regularisations replace the KL anchor: a target margin, or the SFT loss itself.",
        "ORPO merges SFT and preference optimisation into a single stage.",
      ],
      models: "the policy",
      profile: { signal: "preference pairs", data: "offline", answers: "off-policy", grain: "one comparison per pair" },
      slide: "the-preference-optimization-zoo",
      refs: [
        { label: "SimPO (Meng et al., 2024)", url: ax("2405.14734") },
        { label: "ORPO (Hong et al., 2024)", url: ax("2403.07691") },
      ],
      lora: "sft",
      axes: { data: "offline", dense: false },
    },
    {
      id: "kto",
      name: "KTO: thumbs up and thumbs down",
      short: "KTO",
      family: "prefs",
      summary:
        "Learn from single answers labelled good or bad, with a value function inspired by prospect theory.",
      formula: "s(x,y) = \\log \\frac{\\pi_\\theta(y\\mid x)}{\\pi_\\text{ref}(y\\mid x)} - z_\\text{ref}",
      points: [
        "Binary labels are much cheaper to collect than pairs.",
        "Good answers must gain probability relative to the reference more than an average answer does; bad answers must lose more.",
        "Separate weights for good and bad examples suit unbalanced or noisy data.",
      ],
      models: "the policy and the frozen reference",
      profile: { signal: "answers rated good or bad", data: "offline", answers: "off-policy", grain: "one rating per answer" },
      slide: "kto-thumbs-up-and-thumbs-down",
      refs: [{ label: "Ethayarajh et al., 2024", url: ax("2402.01306") }],
      lora: "pref",
      axes: { data: "offline", dense: false },
    },
    {
      id: "testTime",
      name: "Test-time compute: search at inference",
      short: "Test-time search",
      family: "inference",
      summary: "Sample several answers and keep one: no training, but more compute at every query.",
      points: [
        "Repeated sampling raises pass@k steadily with the number of samples, so the bottleneck is the choice of the answer.",
        "The best strategy depends on the difficulty of the question. Chosen per question, it lets a small model beat a model 14 times larger at equal FLOPs, on problems that it solves sometimes.",
        "The cost is paid at each query rather than once: the trade-off with training depends on how many queries the model will serve.",
      ],
      models: "the policy and the scorer",
      profile: { signal: "the scorer, at inference", data: "none: no training", answers: "the model's own samples", grain: "per answer, or per step with a PRM" },
      slide: "test-time-compute",
      refs: [
        { label: "Snell et al., 2024", url: ax("2408.03314") },
        { label: "Brown et al., 2024", url: ax("2407.21787") },
        { label: "Self-consistency (Wang et al., 2023)", url: ax("2203.11171") },
      ],
      lora: "none",
      axes: { data: "none", dense: false },
      path: "reward/program/bit/outcome/answer/search",
    },
    {
      id: "rft",
      name: "Rejection sampling fine-tuning",
      short: "Rejection sampling FT",
      family: "rl",
      summary:
        "Sample $K$ answers per prompt, keep those that the scorer accepts, fine-tune on them with SFT, and repeat.",
      points: [
        "RL with a reward in $\\{0, 1\\}$ and no negative signal: the wrong answers are thrown away.",
        "The training answers are written in the style of the model, close to its own distribution.",
        "Also called expert iteration: STaR, ReST, the post-training of Llama 2 and 3, the third stage of DeepSeek R1.",
      ],
      models: "the policy and the scorer",
      profile: { signal: "a scorer, used as a filter", data: "online, in rounds", answers: "on-policy", grain: "one filter per answer" },
      slide: "labels-from-the-model-itself",
      refs: [
        { label: "STaR (Zelikman et al., 2022)", url: ax("2203.14465") },
        { label: "RFT (Yuan et al., 2023)", url: ax("2308.01825") },
        { label: "ReST (Gulcehre et al., 2023)", url: ax("2308.08998") },
      ],
      lora: "sft",
      axes: { data: "online", dense: false },
      path: "reward/program/bit/outcome/answer/train/filter",
    },
    {
      id: "ppo",
      name: "PPO",
      short: "PPO",
      family: "rl",
      summary:
        "Policy gradient with a learned value model as a per-token baseline, and a clipped importance ratio to reuse each batch for several gradient steps.",
      formula:
        "\\mathcal{L}^{\\text{PPO}} = \\mathbb{E}_t\\Big[\\min\\big(\\rho_t A_t,\\ \\mathrm{clip}(\\rho_t, 1 - \\epsilon, 1 + \\epsilon)\\, A_t\\big)\\Big]",
      points: [
        "The algorithm of RLHF, from InstructGPT on.",
        "With a learned reward, four models in memory: the policy, the value model, the reference and the reward model, about 560 GB of weights for a 70B model.",
        "Sensitive to its hyperparameters, and every step requires generation.",
      ],
      models: "the policy, the value model, the reference and the scorer",
      profile: { signal: "a reward", data: "online", answers: "on-policy (reused for a few steps)", grain: "an advantage at every token" },
      slide: "the-ppo-update-clipping",
      refs: [
        { label: "Schulman et al., 2017", url: ax("1707.06347") },
        { label: "GAE (Schulman et al., 2016)", url: ax("1506.02438") },
      ],
      lora: "rl",
      axes: { data: "online", dense: false },
      path: "reward/compare/humans/rm/train/value",
    },
    {
      id: "grpo",
      name: "GRPO",
      short: "GRPO",
      family: "rl",
      summary:
        "Sample a group of $G$ answers per prompt; the advantage of each answer is its reward, normalised by the mean and the standard deviation of the group.",
      formula: "A_i = \\frac{r_i - \\bar{r}}{\\sigma_r}",
      points: [
        "PPO without the value model: the group is a Monte Carlo baseline. RLOO uses the mean of the other answers.",
        "A group in which all answers get the same reward gives no signal.",
        "Fixes of 2025: Dr. GRPO removes the length and standard deviation normalisations; DAPO raises the upper clip and drops the groups without signal; GSPO uses one ratio per answer.",
      ],
      models: "the policy, the reference (often dropped, $\\beta = 0$) and the scorer",
      profile: { signal: "a reward", data: "online", answers: "on-policy", grain: "one advantage per answer" },
      slide: "grpo-group-relative-policy-optimization",
      refs: [
        { label: "DeepSeekMath (Shao et al., 2024)", url: ax("2402.03300") },
        { label: "RLOO (Ahmadian et al., 2024)", url: ax("2402.14740") },
        { label: "Dr. GRPO", url: ax("2503.20783") },
        { label: "DAPO", url: ax("2503.14476") },
        { label: "GSPO", url: ax("2507.18071") },
      ],
      lora: "rl",
      axes: { data: "online", dense: false },
      path: "reward/program/bit/outcome/answer/train/group/std",
    },
    {
      id: "maxrl",
      name: "MaxRL: maximum likelihood RL",
      short: "MaxRL",
      family: "rl",
      summary:
        "With a binary reward, maximise $\\log p$ instead of $p$: average the gradients of the correct answers only, dividing by their number.",
      formula: "\\nabla_\\theta \\log p = \\sum_{k \\geq 1} \\frac{1}{k}\\, \\nabla_\\theta\\, \\mathrm{pass@}k",
      points: [
        "The advantage is $(r_i - \\hat p)/\\hat p$: one correct answer out of 16 gets 15, against $\\sqrt{15} \\approx 3.9$ in GRPO.",
        "More answers per prompt bring it closer to maximum likelihood; in GRPO they only reduce the variance.",
        "Matches or beats GRPO in pass@1 and improves pass@k: up to 20 times fewer samples for the same pass@k.",
      ],
      models: "the policy and the scorer",
      profile: { signal: "a binary reward", data: "online", answers: "on-policy", grain: "one advantage per answer" },
      slide: "maxrl-the-algorithm",
      refs: [{ label: "Tajwar et al., 2026", url: ax("2602.02710") }],
      lora: "rl",
      axes: { data: "online", dense: false },
      path: "reward/program/bit/outcome/answer/train/group/ml",
    },
  ];

  // ------------------------------------------------------------------ components (reward sources)

  export const components: Component[] = [
    {
      id: "rlvr",
      name: "Verifiable reward (RLVR)",
      short: "verifier",
      summary:
        "A program checks the final answer, and a rule checks the format. Nothing is learned, so the reward cannot be fooled the way a reward model can; only the final answer is checked, not the reasoning.",
      search: "With a perfect verifier, keeping a correct answer among $N$ reaches pass@$N$.",
      slide: "reinforcement-learning-with-verifiable-rewards",
      refs: [
        { label: "Tülu 3 (Lambert et al., 2024)", url: ax("2411.15124") },
        { label: "DeepSeek R1 (2025)", url: ax("2501.12948") },
      ],
    },
    {
      id: "rlcr",
      name: "Calibrated confidence (RLCR)",
      short: "RLCR",
      summary:
        "The model gives an answer and a confidence $q$. With the Brier score, the expected penalty is $(q - p)^2 + p(1 - p)$, smallest at the true probability $p$: same accuracy as RLVR, much better calibration.",
      formula: "R = c - (q - c)^2, \\qquad c = \\mathbb{1}[\\text{correct}]",
      search: "A vote weighted by the stated confidences beats a plain majority vote.",
      slide: "rewarding-calibrated-confidence",
      refs: [
        { label: "Damani et al., 2025", url: ax("2507.16806") },
        { label: "Kalai et al., 2025", url: ax("2509.04664") },
      ],
    },
    {
      id: "prm",
      name: "Process reward model (PRM)",
      short: "PRM",
      summary:
        "Scores each step of a reasoning. Trained on human labels of steps (PRM800K), or on rollouts: a step is good when completions from it reach the correct answer (Math-Shepherd). DeepSeek R1 gave it up: steps are hard to delimit and to label, and a learned PRM gets hacked.",
      search:
        "A beam search over the steps keeps the partial answers that the PRM scores best. Choosing the best of 1,860 answers solves 78.2% of MATH with a PRM, 72.4% with an outcome reward model.",
      grain: "a reward at every step",
      slide: "outcome-and-process-rewards",
      refs: [
        { label: "Lightman et al., 2023", url: ax("2305.20050") },
        { label: "Math-Shepherd (Wang et al., 2024)", url: ax("2312.08935") },
        { label: "Uesato et al., 2022", url: ax("2211.14275") },
      ],
    },
    {
      id: "rubric",
      name: "Rubrics as rewards",
      short: "rubric judge",
      summary:
        "For each prompt, a list of weighted criteria; a judge model checks each one, and the reward is the weighted fraction met. Up to 31% better (relative) than a judge giving a single score, on HealthBench.",
      search: "Best-of-$N$ by the rubric score of the judge.",
      slide: "rubrics-as-rewards",
      refs: [
        { label: "Gunjal et al., 2025", url: ax("2507.17746") },
        { label: "HealthBench (OpenAI, 2025)", url: ax("2505.08775") },
      ],
    },
    {
      id: "humanPrefs",
      name: "Human preferences",
      short: "human comparisons",
      summary:
        "Annotators see two answers to the same prompt and pick the better one; the triples (prompt, chosen, rejected) number in the tens to hundreds of thousands.",
      search: "",
      slide: "collecting-human-preferences",
      refs: [
        { label: "Christiano et al., 2017", url: ax("1706.03741") },
        { label: "InstructGPT (Ouyang et al., 2022)", url: ax("2203.02155") },
      ],
    },
    {
      id: "aiPrefs",
      name: "AI feedback (RLAIF, Constitutional AI)",
      short: "AI comparisons",
      summary:
        "A model compares answers according to a written constitution. AI labels are cheap and consistent, and human effort moves to writing and testing the principles. RLCD even skips the comparison, with prompts that encourage or discourage the principle.",
      search: "",
      slide: "rlaif-ai-feedback-instead-of-human-feedback",
      refs: [
        { label: "Constitutional AI (Bai et al., 2022)", url: ax("2212.08073") },
        { label: "RLCD (Yang et al., 2024)", url: ax("2307.12950") },
      ],
    },
    {
      id: "rewardModel",
      name: "Reward model (Bradley-Terry)",
      short: "reward model",
      summary:
        "Usually the SFT model with a scalar head, trained so that the chosen answer scores higher than the rejected one. Optimised too hard, it gets hacked: length, sycophancy, formatting.",
      formula: "\\mathcal{L}_{\\text{RM}} = -\\log\\sigma\\big(r_\\phi(x, y_w) - r_\\phi(x, y_l)\\big)",
      search:
        "Best-of-$N$ against the reward model needs no training, and is the baseline to beat: compare RL with it at the same KL.",
      slide: "the-reward-model",
      refs: [{ label: "Gao et al., 2023 (overoptimisation)", url: ax("2210.10760") }],
    },
    {
      id: "ttrl",
      name: "Majority vote as label (TTRL)",
      short: "majority vote",
      summary:
        "Sample a group of answers, take the most frequent one as the label, and reward agreement with it. Spurious rewards are a warning: on Qwen2.5-Math, even random rewards raised MATH-500 by 21 points.",
      search: "This is self-consistency, maj@$k$: keep the most frequent answer, with no oracle and no training.",
      slide: "rewards-without-labels",
      refs: [
        { label: "TTRL (Zuo et al., 2025)", url: ax("2504.16084") },
        { label: "Spurious rewards (Shao et al., 2025)", url: ax("2506.10947") },
      ],
    },
    {
      id: "intuitor",
      name: "Self-certainty (INTUITOR)",
      short: "self-certainty",
      summary:
        "The reward is the self-certainty of the model: the distance of its next-token distributions from the uniform one.",
      search: "Keep the answer that the model is most certain of.",
      slide: "rewards-without-labels",
      refs: [{ label: "INTUITOR (Zhao et al., 2025)", url: ax("2505.19590") }],
    },
  ];

  // ------------------------------------------------------------------ named recipes

  export const recipes: Recipe[] = [
    { when: ["prefWho.humans", "prefUse.rm", "method:ppo"], text: "This is **RLHF**, the recipe of InstructGPT and ChatGPT." },
    { when: ["prefWho.ai", "prefUse.rm", "useScore.train"], text: "This is **RLAIF**, as in Constitutional AI." },
    { when: ["confidence.answer", "method:grpo"], text: "This is **RLVR with GRPO**, the recipe of DeepSeek R1." },
    { when: ["confidence.answer", "method:maxrl"], text: "This is the setting of MaxRL: binary verifiable rewards on math." },
    { when: ["confidence.conf", "useScore.train"], text: "This is **RLCR** (Damani et al., 2025)." },
    { when: ["stepCredit.process", "method:ppo"], text: "This is **Math-Shepherd**: Mistral-7B with PPO and a reward at the end of each step, from 28.6% to 33.0% on MATH." },
    { when: ["scorer.rubric", "useScore.train"], text: "This is **Rubrics as Rewards** (Gunjal et al., 2025)." },
    { when: ["prefUse.rm", "method:rft"], text: "Llama 2 alternated rejection sampling against its reward model with PPO." },
    { when: ["scorer.program", "method:rft"], text: "This is **STaR** and **ReST**, and the third stage of DeepSeek R1, on 600,000 reasoning traces." },
    { when: ["noLabel.vote", "useScore.train"], text: "This is **TTRL** (Zuo et al., 2025)." },
    { when: ["noLabel.certainty", "useScore.train"], text: "This is **INTUITOR** (Zhao et al., 2025)." },
    { when: ["noLabel.vote", "method:testTime"], text: "This is **self-consistency** (Wang et al., 2023), reported as maj@$k$ or cons@$k$." },
    { when: ["stepCredit.process", "method:testTime"], text: "This is the PRM-guided search of Snell et al. (2024)." },
  ];

  export const familyNames: Record<Family, string> = {
    labels: "labels",
    teacher: "a stronger model",
    prefs: "preferences",
    rl: "reinforcement learning",
    self: "self-distillation",
    inference: "inference",
  };

  // Notes on LoRA, by kind of method; shown with the choice of the parameters to train.
  export const loraNotes: Record<"full" | "lora" | "qlora", Record<LoraKind, string>> = {
    full: {
      sft: "All the parameters: for a 70B model, about 560 GB for the weights, the gradients and the Adam states.",
      rl: "All the parameters: for a 70B model, about 560 GB for the weights, the gradients and the Adam states, and a separate copy for the reference.",
      pref: "All the parameters, and a separate frozen copy for the reference model.",
      distill: "All the parameters of the student; the teacher is only run forward.",
      none: "",
    },
    lora: {
      sft: "In SFT, LoRA **learns less and forgets less** than full fine-tuning (Biderman et al., 2024): enough for a format or a tone, not for a new domain.",
      rl: "A reward carries a few bits per answer, so RL needs little capacity: **rank-1 LoRA** matched full fine-tuning on math (Schulman et al., 2025). The reference is the base model with the adapter switched off.",
      pref: "The reference model **comes for free**: it is the base model with the adapter switched off.",
      distill: "The student trains a low-rank update; a dense target at every token needs more capacity than a reward.",
      none: "",
    },
    qlora: {
      sft: "The frozen weights in 4 bits (NF4), the adapters in 16 bits: a 65B model on a single 48 GB GPU (Dettmers et al., 2023).",
      rl: "The frozen weights in 4 bits, the adapters in 16 bits; generation, the expensive part of RL, runs on the quantized model.",
      pref: "The frozen weights in 4 bits, the adapters in 16 bits; the reference is still free.",
      distill: "The frozen weights of the student in 4 bits, the adapters in 16 bits.",
      none: "",
    },
  };

  export const loraRefs: Ref[] = [
    { label: "LoRA (Hu et al., 2021)", url: ax("2106.09685") },
    { label: "QLoRA (Dettmers et al., 2023)", url: ax("2305.14314") },
    { label: "Biderman et al., 2024", url: ax("2405.09673") },
    { label: "LoRA Without Regret (Schulman et al., 2025)", url: "https://thinkingmachines.ai/blog/lora/" },
  ];
}
