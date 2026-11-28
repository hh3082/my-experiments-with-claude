# Copyright (c) 2026 Harsha Honnappa
# SPDX-License-Identifier: MIT (see LICENSE at the top of the skills folder)
"""Helpers for lab notebooks that call local language models through Ollama.

Students' laptops can rarely hold two models at once, so every call goes
through `holding(model)`, which unloads every other model first and unloads
this one afterwards, also when a cell stops on an error or an interrupt.

    from local_models import holding, chat, read_with_schema

    with holding("qwen2.5:3b"):
        reply = chat("qwen2.5:3b", [{"role": "user", "content": "..."}])

`read_with_schema` constrains the reply to a JSON schema. A schema guarantees a
valid label, not a correct one; define every label in the prompt as well, and
let code do any counting or arithmetic.

Requires the `requests` package and a running Ollama server
(OLLAMA_URL, default http://localhost:11434). For another local runtime,
replace the bodies of `installed`, `loaded`, `unload`, `use_model` and `chat`
and keep their signatures, so that the notebooks do not change.
"""
import contextlib
import json
import os
import time

import requests

OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11434")
KEEP_ALIVE = "1m"   # Ollama drops a model this long after its last request, should a kernel stop first


class ServerDown(RuntimeError):
    pass


def server_up():
    """Whether the Ollama server answers."""
    try:
        requests.get(f"{OLLAMA}/api/version", timeout=5).raise_for_status()
        return True
    except requests.RequestException:
        return False


def _require_server():
    if not server_up():
        raise ServerDown(f"no Ollama server at {OLLAMA}; start Ollama (or set OLLAMA_URL) and run the cell again")


def _base(name):
    return name[:-7] if name.endswith(":latest") else name


def installed(model):
    """Whether Ollama has the model on disk."""
    try:
        have = {m["name"] for m in requests.get(f"{OLLAMA}/api/tags", timeout=10).json().get("models", [])}
    except requests.RequestException:
        return False
    return model in have or model + ":latest" in have


def loaded():
    """The models Ollama holds in memory now."""
    try:
        return [m["name"] for m in requests.get(f"{OLLAMA}/api/ps", timeout=10).json().get("models", [])]
    except requests.RequestException:
        return []


def unload(model, wait=60):
    """Ask Ollama to drop a model from memory, and wait until it has."""
    try:
        requests.post(f"{OLLAMA}/api/generate", json={"model": model, "keep_alive": 0}, timeout=120)
    except requests.RequestException:
        return
    t0 = time.time()
    while _base(model) in map(_base, loaded()) and time.time() - t0 < wait:
        time.sleep(0.5)


def use_model(model, quiet=False):
    """Unload every other model, then load this one."""
    _require_server()
    if not installed(model):
        raise RuntimeError(f"{model} is not installed; run: ollama pull {model}")
    for m in loaded():
        if _base(m) != _base(model):
            if not quiet:
                print(f"unloading {m} to make room")
            unload(m)
    t0 = time.time()
    requests.post(f"{OLLAMA}/api/generate", json={"model": model, "keep_alive": KEEP_ALIVE},
                  timeout=600).raise_for_status()
    if not quiet:
        print(f"{model} loaded in {time.time() - t0:.0f} s")


@contextlib.contextmanager
def holding(model, quiet=False):
    """Load the model for the block and unload it afterwards."""
    try:
        use_model(model, quiet)
        yield
    finally:
        unload(model)


def chat(model, messages, schema=None, max_tokens=1024, timeout=1800):
    """One request with sampling turned off (temperature 0), so that results repeat."""
    body = {"model": model, "messages": messages, "stream": False, "keep_alive": KEEP_ALIVE,
            "options": {"temperature": 0, "num_ctx": 8192, "num_predict": max_tokens}}
    if schema is not None:
        body["format"] = schema
    try:
        r = requests.post(f"{OLLAMA}/api/chat", json=body, timeout=timeout)
    except requests.ConnectionError:
        _require_server()
        raise
    r.raise_for_status()
    return r.json()["message"]["content"]


def _field(spec):
    """Schema for one field. spec is a list of allowed values, "number", "integer", "string",
    "boolean", or ["list", <spec>] for a field that can hold several values."""
    if isinstance(spec, list) and spec and spec[0] == "list":
        return {"type": "array", "items": _field(spec[1])}
    if isinstance(spec, (list, tuple)):
        return {"enum": list(spec) + [None]}
    return {"type": [spec, "null"]}


def label_schema(fields):
    """A JSON schema for a reply with one field per key; every field may be null.

    fields = {"component": ["deck", "superstructure", "substructure"],
              "defects": ["list", ["crack", "spall", "scour", "corrosion"]],
              "crack_width_mm": "number",
              "rating_in_note": ["list", "integer"]}
    """
    return {"type": "object", "required": list(fields),
            "properties": {k: _field(v) for k, v in fields.items()}}


def read_with_schema(model, system, entry, fields=None, schema=None, max_tokens=300):
    """Labels for one free-text entry, constrained by `fields` (see label_schema) or a full `schema`."""
    if schema is None:
        schema = label_schema(fields)
    reply = chat(model, [{"role": "system", "content": system}, {"role": "user", "content": entry}],
                 schema=schema, max_tokens=max_tokens)
    return json.loads(reply)
