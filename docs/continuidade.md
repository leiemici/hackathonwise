# Continuidade em outra máquina

Última revisão: 19/08/2026.

## O que o Git carrega e o que não carrega

O repositório leva toda a documentação, os catálogos sanitizados em `data/` e o utilitário de auditoria. **Não leva os HARs** — `har/*.har` está ignorado de propósito, porque HAR bruto contém cookie de sessão, cabeçalho de autenticação e telemetria de terceiros.

Também ficam de fora `.neocortex/` (estado local do orquestrador) e qualquer `.zip`.

Então, quando uma máquina realmente precisar reproduzir a auditoria, transfira por fora do Git apenas os HARs locais necessários — inclusive `todos.har`, `testes.har` e `diversas.har` — e qualquer anotação que ainda não virou documento. O nome de uma captura não é contrato; o inventário publicável e sanitizado está na [`auditoria-hars-novos.md`](meteorologia/auditoria-hars-novos.md).

Transfira por pen drive, pasta local ou um canal privado. Não suba em serviço público, não anexe em issue, não cole em chat compartilhado.

## Passos na máquina nova

```powershell
git clone https://github.com/leiemici/hackathonwise.git
cd hackathonwise
git status
git log --oneline -10
```

Depois copie os HARs para `har/` e confirme que o `.gitignore` já está valendo:

```powershell
git status --short   # nenhum .har deve aparecer aqui
```

Se algum `.har` aparecer como não rastreado apesar do `.gitignore`, pare e corrija o ignore antes de qualquer `git add`.

## Prompt para retomar o trabalho

```text
Continue o projeto de mapeamento das fontes agropecuárias e meteorológicas a partir do estado atual deste repositório.

Antes de modificar qualquer arquivo:

1. Leia integralmente README.md, docs/api-map.md, docs/data-quality.md,
   docs/apis/*.md, docs/meteorologia/*.md e docs/continuidade.md;
2. Execute git status --short e git log --oneline -10;
3. Preserve todo trabalho existente e não reverta alteração de outro colaborador;
4. Localize os HARs em har/ — eles não vêm pelo Git;
5. Não use Playwright como solução de extração. Playwright serve só para navegar,
   aplicar filtro, observar carregamento e validar chamada. A documentação e a
   integração final ficam 100% em HTTP/API, download ou serviço identificado;
6. Nunca publique cookie, token, credencial, parâmetro de sessão ou dado pessoal
   vindo de HAR.

Contexto já confirmado, não refazer:

- CEAGESP e CONAB/PROHORT/Pentaho já tiveram HAR analisado e contrato documentado.
- O endpoint CDA do Pentaho responde 401 sem sessão; a ponte de sessão é obrigatória
  e já está descrita em docs/api-map.md.
- A camada de clima está verificada em docs/meteorologia/fontes-clima-risco.md, com
  código HTTP real de 19/08/2026.
- todos.har e testes.har já foram auditados e reconciliados com diversas.har em
  docs/meteorologia/auditoria-hars-novos.md. Agritempo respondeu com mapas e JSON,
  mas o acesso observado é autenticado/interno e não deve ser chamado de API aberta.
- ANA/NASA continuam limitados ao que a auditoria comprovou; lacuna não vira contrato.

Regra de classificação que vale em todo documento novo:

- API aberta anônima, API documentada com credencial, download público e portal sem
  contrato são quatro coisas diferentes e não podem ser chamadas de "API pública".
- Endpoint descoberto por HAR não vira API pública sem documentação, licença e
  compromisso de estabilidade.
- Todo documento precisa registrar limite de data, filtro, paginação, atraso de
  carregamento, granularidade, unidade, frequência de atualização e a diferença
  entre preço diário, modal, médio, mínimo e máximo.

Próximo passo sugerido: executar P1.02, documentando e testando o acesso Agritempo
isoladamente, sem reutilizar credencial do HAR; validar termos, legenda, unidade,
semântica de data e estabilidade antes de qualquer integração persistente.
```

## Portão de validação

Este repositório é de documentação — não há suíte de teste nem build. A validação é de conteúdo:

1. Toda afirmação de disponibilidade precisa de código HTTP obtido por chamada real, com data.
2. Todo link interno precisa resolver.
3. `git status --short` não pode listar `.har`, `.zip` ou `.neocortex/`.
