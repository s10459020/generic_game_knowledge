const fs = require('fs');
const path = require('path');
const { lint } = require('../t20_r20_return/tools/exchange-lint.js');

const root = process.argv[2];
const manifest = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const contribution = JSON.parse(fs.readFileSync(path.join(root, 'CONTRIBUTION.json'), 'utf8'));
const expectedBase = {
  location: 'github:s10459020/generic_game_knowledge/handoffs/T07/AI-NATIVE-FRAMEWORK-R3/source-discovery-integration-r1/manifest-reconciled.json',
  revision: '3807eda37e1fb39e5203f88a45c597ffd3b1c5f3',
  digest: 'd66a4ffc64d52ffb2c74879f64042dec8cdea530'
};
const result = lint(contribution, manifest, expectedBase, []);
fs.writeFileSync(path.join(root, 'LINT_RESULT.json'), JSON.stringify({
  schema: 'ggk.t20.stock_flow_r20.lint_result',
  method: 'fixed exchange-lint.js @e0c7f7ed47f132f33e94788bfcf9f1babcd48430',
  ...result
}, null, 2) + '\n', 'utf8');
console.log(JSON.stringify(result));
process.exit(result.ok ? 0 : 1);
