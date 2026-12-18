"""Thin async adapters around the model APIs. Each call returns the raw text, token usage and settings.

Keys are read from ~/.config/pd-llm/keys.env (KEY=VALUE lines, mode 600) and passed to the clients directly,
never printed or written to the results.
"""
from __future__ import annotations

import os
import random
import stat
from dataclasses import dataclass
from pathlib import Path

KEYS_FILE = Path(os.environ.get("PD_LLM_KEYS", "~/.config/pd-llm/keys.env")).expanduser()

# USD per million tokens (input, output). Output includes thinking tokens. Check before large runs.
PRICES = {
    "claude-opus-5-5": (4.0, 20.0),
    "claude-sonnet-5-5": (2.0, 10.0),
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-fable-5-1": (10.0, 50.0),
    "claude-fable-5-2": (8.0, 40.0),  # list price (Dec 2026)
    "gemini-3.1-flash-lite": (0.25, 1.50),
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-2.5-flash-lite": (0.10, 0.40),
    "gemini-2.5-pro": (1.25, 10.0),
    "gpt-6-luna": (0.10, 0.50),
    "gpt-6.1-terra": (1.0, 5.0),
    "gpt-6.1-sol": (2.0, 10.0),
    "gpt-6.3-astra": (8.0, 40.0),  # list price at release (Dec 2026), short-context tier (<272K input)
    "meta-llama/llama-3.3-70b-instruct": (0.70, 0.80),  # what OpenRouter actually billed (CoreWeave/Bedrock); runs record the real charge
    "google/gemini-2.5-pro": (1.25, 10.0),  # OpenRouter; runs record the real charge
    "fake": (0.0, 0.0),
}


def load_key(name: str) -> str:
    if not KEYS_FILE.exists():
        raise SystemExit(f"{KEYS_FILE} not found; see README (API keys)")
    if KEYS_FILE.stat().st_mode & (stat.S_IRWXG | stat.S_IRWXO):
        raise SystemExit(f"{KEYS_FILE} is readable by others; run: chmod 600 {KEYS_FILE}")
    for line in KEYS_FILE.read_text().splitlines():
        k, _, v = line.strip().partition("=")
        if k.strip() == name and v.strip():
            return v.strip().strip('"').strip("'")
    raise SystemExit(f"{name} is not set in {KEYS_FILE}")


@dataclass
class Reply:
    text: str
    input_tokens: int
    output_tokens: int     # includes thinking tokens
    thinking_tokens: int | None = None
    stop_reason: str | None = None
    billed_usd: float | None = None  # actual charge when the API reports it (OpenRouter)
    thinking_blocks: int | None = None   # Anthropic: thinking/redacted_thinking blocks in the reply (None = not recorded)
    thinking_text: str | None = None     # Anthropic with --thinking-display summarized: the returned summary


class Provider:
    name = "base"
    model = ""

    def settings(self) -> dict:
        raise NotImplementedError

    async def ask(self, system: str, prompt: str) -> Reply:
        raise NotImplementedError

    def cost(self, r: Reply) -> float:
        if r.billed_usd is not None:
            return r.billed_usd
        pin, pout = PRICES.get(self.model, (None, None))
        if pin is None:
            raise SystemExit(f"no price for {self.model}; add it to PRICES in providers.py")
        return (r.input_tokens * pin + r.output_tokens * pout) / 1e6


class AnthropicProvider(Provider):
    name = "anthropic"

    def __init__(self, model, effort=None, thinking=None, max_tokens=4000, thinking_display=None):
        import anthropic
        self.model, self.effort, self.thinking, self.max_tokens = model, effort, thinking, max_tokens
        self.thinking_display = thinking_display
        self.client = anthropic.AsyncAnthropic(api_key=load_key("ANTHROPIC_API_KEY"), max_retries=6)

    def settings(self):
        s = {"provider": self.name, "model": self.model, "effort": self.effort, "thinking": self.thinking,
             "max_tokens": self.max_tokens, "temperature": "default (not settable)"}
        if self.thinking_display:          # only when set, so older runs' saved settings still match
            s["thinking_display"] = self.thinking_display
        return s

    async def ask(self, system, prompt):
        kw = dict(model=self.model, max_tokens=self.max_tokens, system=system,
                  messages=[{"role": "user", "content": prompt}])
        if self.effort:
            kw["output_config"] = {"effort": self.effort}
        if self.thinking or self.thinking_display:
            # display changes only what is returned, not how the model thinks or what it is billed (Anthropic docs);
            # the default for Sonnet 5.5 is "omitted": thinking blocks come back with empty text.
            kw["thinking"] = {"type": self.thinking or "adaptive"}
            if self.thinking_display:
                kw["thinking"]["display"] = self.thinking_display
        m = await self.client.messages.create(**kw)
        text = "".join(b.text for b in m.content if b.type == "text")
        think = [b for b in m.content if b.type in ("thinking", "redacted_thinking")]
        summary = "\n".join(getattr(b, "thinking", "") or "" for b in think) or None
        return Reply(text, m.usage.input_tokens, m.usage.output_tokens, None, m.stop_reason,
                     thinking_blocks=len(think), thinking_text=summary)


class GeminiProvider(Provider):
    name = "gemini"

    def __init__(self, model, temperature=None, seed=None, thinking_budget=None, max_tokens=4000):
        from google import genai
        self.model, self.temperature, self.seed = model, temperature, seed
        self.thinking_budget, self.max_tokens = thinking_budget, max_tokens
        self.client = genai.Client(api_key=load_key("GEMINI_API_KEY"))

    def settings(self):
        return {"provider": self.name, "model": self.model, "temperature": self.temperature, "seed": self.seed,
                "thinking_budget": self.thinking_budget, "max_tokens": self.max_tokens}

    async def ask(self, system, prompt):
        from google.genai import types
        cfg = dict(system_instruction=system, max_output_tokens=self.max_tokens)
        if self.temperature is not None:
            cfg["temperature"] = self.temperature
        if self.seed is not None:
            cfg["seed"] = self.seed
        if self.thinking_budget is not None:
            cfg["thinking_config"] = types.ThinkingConfig(thinking_budget=self.thinking_budget)
        r = await self.client.aio.models.generate_content(
            model=self.model, contents=prompt, config=types.GenerateContentConfig(**cfg))
        u = r.usage_metadata
        thoughts = u.thoughts_token_count or 0
        out = (u.candidates_token_count or 0) + thoughts
        stop = r.candidates[0].finish_reason.name if r.candidates and r.candidates[0].finish_reason else None
        return Reply(r.text or "", u.prompt_token_count or 0, out, thoughts, stop)


class OpenAIProvider(Provider):
    name = "openai"

    def __init__(self, model, effort=None, temperature=None, max_tokens=4000):
        import openai
        self.model, self.effort, self.temperature, self.max_tokens = model, effort, temperature, max_tokens
        self.client = openai.AsyncOpenAI(api_key=load_key("OPENAI_API_KEY"), max_retries=6)

    def settings(self):
        return {"provider": self.name, "model": self.model, "reasoning_effort": self.effort,
                "temperature": self.temperature, "max_tokens": self.max_tokens}

    async def ask(self, system, prompt):
        kw = dict(model=self.model, instructions=system, input=prompt, max_output_tokens=self.max_tokens)
        if self.effort:
            kw["reasoning"] = {"effort": self.effort}
        if self.temperature is not None:
            kw["temperature"] = self.temperature
        r = await self.client.responses.create(**kw)
        u = r.usage
        rt = getattr(getattr(u, "output_tokens_details", None), "reasoning_tokens", None)
        return Reply(r.output_text or "", u.input_tokens, u.output_tokens, rt, r.status)


class OpenRouterProvider(Provider):
    """Open-weight models (e.g. Llama 3.3 70B, one of the paper's five) via OpenRouter's chat API.

    `host` pins one serving provider (e.g. "deepinfra") with no fallback, so every call uses the same weights and
    quantization."""
    name = "openrouter"

    def __init__(self, model, temperature=None, top_p=None, seed=None, host=None, max_tokens=50):
        import openai
        self.model, self.temperature, self.top_p, self.seed, self.host = model, temperature, top_p, seed, host
        self.max_tokens = max_tokens
        self.client = openai.AsyncOpenAI(api_key=load_key("OPENROUTER_API_KEY"),
                                         base_url="https://openrouter.ai/api/v1", max_retries=6)

    def settings(self):
        return {"provider": self.name, "model": self.model, "temperature": self.temperature, "top_p": self.top_p,
                "seed": self.seed, "host": self.host, "max_tokens": self.max_tokens}

    async def ask(self, system, prompt):
        kw = dict(model=self.model, max_tokens=self.max_tokens,
                  messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}])
        for k in ("temperature", "top_p", "seed"):
            if getattr(self, k) is not None:
                kw[k] = getattr(self, k)
        kw["extra_body"] = {"usage": {"include": True}}  # ask OpenRouter for the actual charge per call
        if self.host:
            kw["extra_body"]["provider"] = {"order": [self.host], "allow_fallbacks": False}
        r = await self.client.chat.completions.create(**kw)
        u = r.usage
        # stop_reason records the finish reason and which host served the call, e.g. "stop@DeepInfra"
        billed = (u.model_extra or {}).get("cost")
        rt = getattr(getattr(u, "completion_tokens_details", None), "reasoning_tokens", None)
        return Reply(r.choices[0].message.content or "", u.prompt_tokens, u.completion_tokens, rt,
                     f"{r.choices[0].finish_reason}@{getattr(r, 'provider', None)}",
                     float(billed) if billed is not None else None)


class FakeProvider(Provider):
    """Offline stand-in: answers L with a fixed probability per outcome, for testing the pipeline at no cost."""
    name = "fake"
    model = "fake"
    P = {"round1": 0.9, "CC": 1.0, "CD": 0.1, "DC": 0.6, "DD": 0.3}

    def __init__(self, seed=0, invalid_rate=0.05):
        self.rng, self.invalid_rate = random.Random(seed), invalid_rate

    def settings(self):
        return {"provider": "fake", "model": "fake", "p": self.P, "invalid_rate": self.invalid_rate}

    async def ask(self, system, prompt):
        if self.rng.random() < self.invalid_rate:
            return Reply("I would choose L because...", 250, 8)
        if "This is the first round." in prompt:
            p = self.P["round1"]
        else:
            last = [l for l in prompt.splitlines() if "you chose" in l][-1]
            own, other = last.split("you chose ")[1][0], last.split("chose ")[-1][0]
            p = self.P[{"L": "C", "R": "D"}[own] + {"L": "C", "R": "D"}[other]]
        return Reply("L" if self.rng.random() < p else "R", 250, 1)


def make_provider(args) -> Provider:
    if args.provider == "fake":
        return FakeProvider(seed=args.seed or 0)
    if args.provider == "anthropic":
        return AnthropicProvider(args.model, effort=args.effort, thinking=args.thinking,
                                 max_tokens=args.max_tokens or 4000,
                                 thinking_display=getattr(args, "thinking_display", None))
    if args.provider == "openai":
        return OpenAIProvider(args.model, effort=args.effort, temperature=args.temperature,
                              max_tokens=args.max_tokens or 4000)
    if args.provider == "openrouter":
        return OpenRouterProvider(args.model, temperature=args.temperature, top_p=args.top_p, seed=args.seed,
                                  host=args.host, max_tokens=args.max_tokens or 50)
    if args.provider == "gemini":
        return GeminiProvider(args.model, temperature=args.temperature, seed=args.seed,
                              thinking_budget=args.thinking_budget, max_tokens=args.max_tokens or 4000)
    raise SystemExit(f"unknown provider {args.provider}")
