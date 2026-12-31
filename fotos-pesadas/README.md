# Fotos Pesadas (iPhone)

Atalho para o app **Atalhos**, que já vem no iPhone. Ele mostra as 50 fotos que mais ocupam espaço, da mais pesada para a mais leve. Você marca as que não quer mais e o iPhone apaga só essas.

Tudo acontece dentro do aparelho: nenhuma foto é enviada para lugar nenhum.

## Instalar (sem computador)

1. No iPhone, abra este link no **Safari** e toque em **Baixar**:
   <https://raw.githubusercontent.com/ineretto/meu-semestre/claude/festive-fermat-6xmpxq/fotos-pesadas/Fotos%20Pesadas.shortcut>
2. Abra o app **Arquivos** → **Explorar** → **Downloads** (pode estar dentro do iCloud Drive), toque em **Fotos Pesadas** e depois em **Adicionar Atalho**.

## Usar

1. Abra o app **Atalhos** e toque em **Fotos Pesadas**. Na primeira vez, permita o acesso a **todas** as fotos. Com milhares de fotos, a lista pode demorar alguns minutos para abrir: deixe o app aberto e a tela ligada.
2. Toque nas fotos que quer apagar e depois no **✓**. O texto acima delas diz o tamanho da mais pesada e da mais leve.
3. O iPhone mostra as fotos marcadas e pergunta mais uma vez antes de apagar. No fim, o atalho diz quantos MB foram.

## O espaço não aparece na hora

As fotos apagadas ficam 30 dias em **Apagados recentemente** e podem ser recuperadas. O espaço só é liberado quando elas saem de lá.

Para liberar na hora: app **Fotos** → **Coleções** → **Utilitários** → **Apagados recentemente** → **Selecionar** → **Apagar tudo**.

Com o **Fotos do iCloud** ligado, apagar no iPhone apaga também do iCloud e dos outros aparelhos.

Se **Otimizar Armazenamento** também estiver ligado, o iPhone guarda versões menores das fotos. Nesse caso, o aparelho libera menos espaço do que o tamanho mostrado; o resto é liberado no iCloud.

## Mudar

- **Quantas fotos aparecem:** no app Atalhos, abra o atalho para editar e mude o limite (50) na ação **Filtrar Imagens**.
- **O resto:** o atalho é gerado por `gerar.py`. Depois de gerar, o arquivo precisa ser assinado para o iPhone aceitar a importação.
