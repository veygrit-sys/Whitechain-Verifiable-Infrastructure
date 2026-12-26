// Exercise the SDK observation boundary only. No HTTPS transport or wallet.
import assert from 'node:assert/strict';
import {createRpc, networks, type Network, type Transport} from './index.ts';

type Scenario = 'stable' | 'wrong-chain' | 'changed-block' | 'interrupted';

function observe(network: Network, scenario: Scenario) {
  let headers = 0;
  // A fresh transport for each attempt. No response is reused after interruption.
  const mock: Transport = async raw => {
    const {id, method, params} = JSON.parse(raw);
    let result;
    switch (method) {
      case 'eth_chainId':
        result = '0x' + (scenario === 'wrong-chain' ? 1 : networks[network]).toString(16);
        break;
      case 'eth_getBlockByNumber': {
        const changed = ++headers === 2 && scenario === 'changed-block';
        result = {number:'0x2a', hash:'0x' + (changed ? 'bb' : 'aa').repeat(32),
                  stateRoot:'0x' + 'cc'.repeat(32)};
        break;
      }
      case 'eth_getProof':
        if (scenario === 'interrupted') throw new Error('mock interrupted');
        result = {address:params[0], storageProof:[]};
        break;
      default:
        throw new Error('unexpected method: ' + method);
    }
    return JSON.stringify({jsonrpc:'2.0', id, result});
  };
  return createRpc(network, mock).obtain([['0x' + '11'.repeat(20), []]]);
}

for (const network of ['testnet', 'mainnet'] as const) {
  await assert.rejects(observe(network,'interrupted'), /mock interrupted/);
  const fresh = await observe(network,'stable');
  assert.equal(fresh.chainId, network === 'testnet' ? 1874 : 1875);
  assert.equal(fresh.status, 'unverified');
  await assert.rejects(observe(network,'wrong-chain'), /wrong chain/);
  await assert.rejects(observe(network,'changed-block'), /block changed/);
  console.log(`PASS | mock ${network} ${fresh.chainId} | restarted: ${fresh.status} | wrong chain and changed block rejected`);
}
