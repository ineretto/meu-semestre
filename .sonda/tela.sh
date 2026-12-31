#!/bin/bash
# tela.sh <classe> <atalho> <quantas marcar> <passos>   (para sozinho em LIMITE segundos e mostra o que deu tempo)
export TEST_RUNNER_SAIDA="$SAIDA" TEST_RUNNER_ATALHO="$2" TEST_RUNNER_MARCAR="$3" TEST_RUNNER_PASSOS="$4"
perl -e 'alarm shift; exec @ARGV' "${LIMITE:-400}" xcodebuild test-without-building -xctestrun "$(ls /tmp/pacote/Products/*.xctestrun | head -1)" -destination "id=$UDID" -only-testing:"UITests/$1" > /tmp/tela.log 2>&1
echo "xcodebuild saiu com $?"
grep -E 'Test Case|error:|LINHA|TOCOU|BOTOES|AVISO|BLOCOS|TEXTOS|PASSO|not be found' /tmp/tela.log | cut -c1-700 | tail -${LINHAS_MAX:-90}
