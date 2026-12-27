import json
import re
from pathlib import Path

import pytest

from gptdoagro.chatbot_core import (
    PromptTemplates,
    ShortTermMemory,
    build_prompt,
    validate_response,
)

TEMPLATES = PromptTemplates(
    system="Você é um assistente.",
    instructions="Use só o DOMAIN_KB.",
    response_format='{"answer": "..."}',
    persona="ExpertBot",
)
KB = [{"id": "kb1", "text": "pH ideal da soja: 5.5 a 6.8."}]


def test_memory_trim_mantem_ultimas():
    m = ShortTermMemory(max_turns=2)
    m.add("a", "1")
    m.add("b", "2")
    m.add("c", "3")
    assert len(m.turns) == 2
    assert m.turns[0] == ("b", "2")
    assert "Usuário: c" in m.format()
    assert "Usuário: a" not in m.format()


def test_memory_max_turns_invalido():
    try:
        ShortTermMemory(max_turns=0)
    except ValueError:
        return
    raise AssertionError("esperava ValueError")


def test_build_prompt_inclui_kb_pergunta_e_formato():
    mem = ShortTermMemory()
    system, user = build_prompt("Qual o pH da soja?", TEMPLATES, KB, mem)
    assert "ExpertBot" in system and "assistente" in system
    assert "[kb1]" in user
    assert "Qual o pH da soja?" in user
    assert "FORMATO_RESPOSTA" in user


def test_validate_response_json_valido():
    raw = 'bla bla {"answer": "ok", "sources": ["kb1"], "confidence": "high"} fim'
    data = validate_response(raw)
    assert data["answer"] == "ok"
    assert data["confidence"] == "high"


def test_validate_response_campo_ausente():
    raw = '{"answer": "ok", "sources": ["kb1"]}'  # falta confidence
    data = validate_response(raw)
    assert data["answer"] == "Erro de validação"
    assert data["confidence"] == "unknown"
    assert "confidence" in data["notes"]


def test_validate_response_sem_json():
    data = validate_response("texto sem json nenhum")
    assert data["answer"] == "Erro de validação"
    assert data["confidence"] == "unknown"
    assert data["sources"] == []


def _validar_do_notebook(texto):
    caminho = Path(__file__).parent.parent / "Projeto_1_Chatbot.ipynb"
    celulas = json.loads(caminho.read_text(encoding="utf-8"))["cells"]
    codigo = next("".join(c["source"]) for c in celulas
                  if "def validate_response" in "".join(c["source"]))
    v = {"re": re, "json": json, "domain_kb": KB}
    exec(codigo, v)
    return v["validate_response"](texto)


@pytest.mark.parametrize("fontes, confianca, sobram", [
    (["kb1"], "high", ["kb1"]),
    (["kb9"], "unknown", []),          # fonte inventada
    (["kb1", "kb9"], "unknown", ["kb1"]),
    ([], "unknown", []),               # resposta sem fonte
    ("kb1", "unknown", []),            # formato errado
])
def test_fontes_conferidas_no_modulo_e_no_notebook(fontes, confianca, sobram):
    bruto = json.dumps({"answer": "ok", "sources": fontes, "confidence": "high"})
    for data in (validate_response(bruto, KB), _validar_do_notebook(bruto)):
        assert data["answer"] == "ok"
        assert data["confidence"] == confianca
        assert data["sources"] == sobram
