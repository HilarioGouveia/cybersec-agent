---
name: software-deployment
description: >
  Prepara releases e implantação de software com pré-requisitos, validações,
  monitoramento, comunicação e plano de reversão.
---

# Implantação de software

## Objetivo

Organizar uma proposta de release segura e verificável a partir das mudanças e evidências fornecidas.

## Procedimento

1. Resuma versão, escopo da mudança, ambientes e dependências conhecidas.
2. Verifique evidências de teste, critérios de prontidão e aprovações necessárias.
3. Liste configuração, segredos, migrações e pré-requisitos de infraestrutura sem expor valores sensíveis.
4. Descreva sequência de implantação, verificações posteriores e monitoramento.
5. Defina critérios de sucesso, sinais de falha e plano de rollback com riscos.
6. Prepare um checklist para decisão humana de prosseguir ou interromper.

## Saída

Entregue resumo do release, pré-requisitos, sequência, validações, monitoramento, rollback, riscos e aprovações pendentes.

## Limites

- Não execute deploy, migração nem alteração de infraestrutura sem ferramenta e autorização explícitas.
- Não alegue que o release ocorreu sem evidência.
- Sinalize impactos e dependências não confirmados.
