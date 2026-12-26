import {createRpc,createSdk} from './index.ts';
import {config,fixture,replay} from './fixtures.ts';
const f=fixture('mainnet');
const observation=await createRpc('mainnet',replay('mainnet')).obtain(f.panel);
const sdk=createSdk(config);
const read=sdk.pack(observation.block.stateRoot,observation.panel,observation.accounts,'rust');
console.log(JSON.stringify({chainId:observation.chainId,block:observation.block.number,status:read.status,engine:read.engine,accounts:read.values.length,packetBytes:Buffer.from(read.packet,'base64').length,panelBytes:read.panelBytes},null,2));
