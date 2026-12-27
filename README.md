# GPTdoagro

Chatbot em português sobre análise de solo e soja. Ele usa um modelo de linguagem
da Groq e só deve responder com o que está na base de conhecimento do notebook.

> É um exemplo didático, com três frases na base. Não substitui um agrônomo.

## Como usar

1. Abra o `Projeto_1_Chatbot.ipynb` no Google Colab.
2. Crie uma chave em [console.groq.com](https://console.groq.com) e guarde nos *Secrets* do Colab com o nome `KEY`. Não escreva a chave no notebook.
3. Rode as células e digite sua pergunta. `sair` encerra.

Quando a resposta não cita uma fonte que existe na base, a confiança vira `unknown`.

## Arquivos

- `Projeto_1_Chatbot.ipynb`: o chatbot completo.
- `gptdoagro/chatbot_core.py`: a montagem do prompt, a memória e a conferência da resposta, sem depender da internet.
- `tests/`: testes. Rode com `pip install pytest` e `pytest -q`.
