# Design — voo-direito-api

Identidade própria: **painel de embarque split-flap** reinterpretado. Nunca a
paleta Armadaine, nunca visual genérico de dashboard.

## Tokens (versionados em `demo/styles.css`)

| Token | Valor | Uso |
|---|---|---|
| `--petroleo` | `#073b4c` | azul petróleo do painel (topo, selos) |
| `--petroleo-fundo` | `#052b38` | fundo profundo do painel e rodapé |
| `--coral` | `#ff7a59` | coral de amanhecer (destaque, botão, faixa) |
| `--coral-forte` | `#c2410c` | coral para texto/foco (contraste AA) |
| `--areia` | `#fff3e2` | areia de terminal (fundo, texto sobre petróleo) |
| `--papel` | `#fffaf1` | cartões |
| `--tinta` / `--tinta-suave` | `#10222b` / `#3d5561` | texto principal/secundário |
| `--verde` | `#0b6e4f` | selo "exigível agora" |

Tipografia: pilha condensada de painel aeroportuário (`Arial Narrow` e
fallbacks) nos títulos/selos, fonte de sistema no texto — sem fonte externa
(CSP e console silencioso). Contraste WCAG AA conferido no axe (critical/
serious = 0) e na leitura dos screenshots.

## Composição

Topo em painel escuro com plaquetas (VOO · DESTINO · ESPERA · DIREITO),
contadores das faixas (2h/4h/7 dias), controles como balcão de atendimento
(slider de espera com plaqueta de horas, situação, bagagem, interruptores) e
quadro de cartões de direitos com selo EXIGÍVEL AGORA / AINDA NÃO, prazo e
fonte. Estados completos: carregando (skeleton + `aria-busy`), vazio (espera
curta), erro (validação), sucesso (resumo + cartões), hover/focus/active/
disabled nos controles. Responsivo 1440×900, 768×1024 e 390×844 sem
sobreposição, corte ou overflow — provado por regressão visual com baselines
versionadas e screenshots olhados.
