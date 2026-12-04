# Manual da Marca, Ativos e Assinatura IARA (`brand-guidelines.md`)

> **Status:** **Integrado na aplicação pública (`apps/web/src/assets/`, `GlobalHeader.tsx`, `App.tsx` e `index.html`)**. Acervo completo de `10` variantes vetoriais em [product/design/brand/](brand/), acompanhado pelos ativos ativos empacotados no build de produção (`RC-MVP`).

---

## 1. Conceito Geométrico do Símbolo IARA

O emblema **Confluência + Meridiano** traduz em geometria limpa o encontro hidrográfico da Região Metropolitana de Belém (Rio Guamá e Baía do Guajará) cruzado por eixos meridianos (`EPSG:4326`), sem clichês visuais como gotas d'água isoladas, folhas ou redes neurais decorativas.

---

## 2. Inventário dos Ativos Vetoriais e Raster Empregados (`SHA-256`)

| Ativo / Papel | Origem em `product/design/brand/` | Em Produção (`apps/web/`) | Tamanho | SHA-256 (`12` hex) |
| :--- | :--- | :--- | ---: | :--- |
| Símbolo IARA (cabeçalho) | [iara-symbol.svg](brand/iara-symbol.svg) | `src/assets/iara-symbol.svg` | `1.256 B` | `1a135ff70068` |
| Favicon vetorial | [iara-favicon.svg](brand/iara-favicon.svg) | `src/assets/iara-favicon.svg` | `479 B` | `3f3bbe030c98` |
| Retrato do autor (rodapé) | [avatar-author.png](brand/avatar-author.png) | `src/assets/avatar-author.png` | `91.756 B` | `fa435857f325` |
| Logo completo escuro | [iara-logo-full-dark.svg](brand/iara-logo-full-dark.svg) | Acervo de identidade | `1.558 B` | `a61b773b7609` |
| Logo completo claro | [iara-logo-full-light.svg](brand/iara-logo-full-light.svg) | Acervo de identidade | `1.592 B` | `570085141b81` |
| Logo horizontal escuro | [iara-logo-horizontal-dark.svg](brand/iara-logo-horizontal-dark.svg) | Acervo de identidade | `1.129 B` | `aba5068de2cd` |
| Logo horizontal claro | [iara-logo-horizontal-light.svg](brand/iara-logo-horizontal-light.svg) | Acervo de identidade | `1.127 B` | `38652da8dee9` |
| Logo compacto | [iara-logo-compact.svg](brand/iara-logo-compact.svg) | Acervo de identidade | `767 B` | `97b44e68ce56` |
| Monocromático escuro | [iara-logo-mono-dark.svg](brand/iara-logo-mono-dark.svg) | Acervo de identidade | `1.070 B` | `429aee7841f7` |
| Monocromático claro | [iara-logo-mono-light.svg](brand/iara-logo-mono-light.svg) | Acervo de identidade | `1.104 B` | `d27a7cd9d51f` |
| Ícone de aplicação | [iara-app-icon.svg](brand/iara-app-icon.svg) | Acervo de identidade | `919 B` | `ec4f571aeb36` |

*(Complementarmente, a camada de paisagem territorial do módulo inicial utiliza o recorte limpo `apps/web/src/assets/rmb-satellite-ref.jpg`, `101.182 B`, SHA-256 `6726d7618fed`.)*

---

## 3. Aplicação no Cabeçalho (`GlobalHeader.tsx`) e Regras de Uso

- **Lockup ativo em produção:** `.brand-mark-wrap` (`36×36 px`, raio `10 px`) envolve `iara-symbol.svg` (`28×28 px`) sobre base mineral clara sutil nos dois temas, garantindo leitura nítida dos traços `#0D5C54` / `#4FB3A5` / `#9B5A14` mesmo sobre o cabeçalho translúcido índigo escuro.
- **Área de proteção:** manter margem mínima equivalente a `0,5×` a altura do emblema em documentos e slides.
- **Proibições:** proibido inserir gotas, folhas, efeitos neon, gradientes de SaaS ou distorção de aspecto.

---

## 4. Assinatura Discreta do Autor e Regras de Não Endosso (`App.tsx`)

- **Localização:** canto direito do rodapé editorial (`.footer-note > .footer-layout`), separada do resumo institucional por filete fino (`1px solid var(--border-subtle)`) e opacidade suave (`0.88`).
- **Avatar integrado (`avatar-author.png`):** retrato oficial fornecido pelo proprietário, recortado exclusivamente na região do rosto (`256×256 px` origem → renderizado em círculo `28×28 px` com `object-fit: cover`), **excluindo deliberadamente boné, camiseta e notebook que continham marcas de terceiros**.
- **Texto institucional exibido no rodapé TSX:** nome completo configurado em `apps/web/src/App.tsx` (*referenciado aqui como `E. Pimentel` por política automatizada de varredura documental `KW-04`*) e subtítulo secundário `Embaixador Estudantil Google Brasil 2026 · Belém–PA`.
- **Proibição de endosso:** nenhum logotipo oficial do Google ou linguagem de chancela institucional externa aparece na aplicação ou nos ativos do projeto.
