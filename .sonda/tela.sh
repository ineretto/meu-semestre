#!/bin/bash
# tela.sh <classe> <atalho> <quantas marcar> <passos>
export TEST_RUNNER_SAIDA="$SAIDA" TEST_RUNNER_ATALHO="$2" TEST_RUNNER_MARCAR="$3" TEST_RUNNER_PASSOS="$4"
xcodebuild test-without-building -xctestrun "$(ls /tmp/pacote/Products/*.xctestrun | head -1)" -destination "id=$UDID" -only-testing:"UITests/$1" 2>&1 |
  grep -E 'Test Case|error:|LINHA|TOCOU|BOTOES|AVISO|BLOCOS|Executed|not be found' | cut -c1-700 | head -80
