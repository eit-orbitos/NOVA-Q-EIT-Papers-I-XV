#!/usr/bin/env node
// Standalone audit of the 50 allcurves shards used by Paper II.
// Node.js 18+ with no external packages. Run with two local input paths:
// node replay_allcurves.cjs /path/to/ecdata/allcurves /path/to/Atlas_V02_index.csv
// The allcurves_50.csv file belongs next to this script. Check out
// https://github.com/JohnCremona/ecdata at a86863f0b7e10496cc45169a3c0b8ff3d55d298a
// (6fedd3ab463a70e52061ebc0b04832ad19fd2e01 has the same allcurves subtree).
// The index comes from eit-orbitos/NOVA-Q-EIT-Papers-I-XV, directory atlas,
// commit fb9396be7d35367ff3dd0c023600459575a441d2. Preserve original line endings.
// The replay checks the recorded labels and exact invariants, not rank proofs.
'use strict'
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const { createHash } = require('node:crypto')
const assert = require('node:assert/strict')
function hash(name, bytes) { return createHash(name).update(bytes).digest('hex') }
function parseAtlas(bytes) {
  assert.equal(hash('sha256', bytes), '0adf3f002103d64f90795e174ef1065ef2ca17ba8b156fe0c3469a5a60f005de', 'unrecognized Atlas V0.2 index')
  const rows = bytes.toString('ascii').trim().split('\n').slice(1).map(r=>r.split(','))
  assert.equal(rows.length, 23661)
  const atlas = new Map()
  for (const r of rows) {
    assert.equal(r.length, 14)
    assert.equal(r[3] === 'V01', Number(r[1]) < 500000)
    if (r[3] !== 'V01') continue
    assert.ok(!atlas.has(r[0]))
    atlas.set(r[0], r)
  }
  assert.equal(atlas.size, 9488)
  return atlas
}
function inspectShard(text, pin, atlas) {
  const range = pin.path.match(/allcurves\.(\d+)-(\d+)$/)
  if (!range || text.length !== Number(pin.size) || /[^\x00-\x7F]/.test(text) || !text.endsWith('\n')) throw Error('invalid file ' + pin.path)
  const lo = Number(range[1]), hi = Number(range[2])
  if (hi-lo !== 9999 || hi>=500000 || lo % 10000) throw Error('unexpected shard range')
  const rows = [0,0,0,0,0], classes = [0,0,0,0,0]
  const seen = new Map(), matched = new Set()
  let last = -1
  for (const line of text.slice(0,-1).split('\n')) {
    const fields = /^([1-9]\d*) ([a-z]+) ([1-9]\d*) \[(-?\d+),(-?\d+),(-?\d+),(-?\d+),(-?\d+)\] ([0-4]) ([1-9]\d*)$/.exec(line)
    if (!fields) throw Error('unrecognised record: '+line)
    const n = Number(fields[1]), c = fields[1]+fields[2], m = Number(fields[3]), rank = Number(fields[9])
    if (n < lo || n > hi || n < last) throw Error('out of range/order: '+line)
    last = n
    let slot = seen.get(c)
    if (!slot) { slot = [rank, 0]; seen.set(c, slot); classes[rank]++ }
    if (slot[0] !== rank || ++slot[1] !== m) throw Error('rank disagreement or non-contiguous member index: '+line)
    rows[rank]++
    if (rank < 3) continue
    const key = c+m, row = atlas.get(key)
    const [a1,a2,a3,a4,a6] = fields.slice(4,9).map(BigInt)
    const b2 = a1*a1+4n*a2, b4 = 2n*a4+a1*a3, b6 = a3*a3+4n*a6
    const c4 = b2*b2-24n*b4, c6 = -b2*b2*b2+36n*b2*b4-216n*b6
    if (!row || matched.has(key) || Number(row[1]) !== n || Number(row[2]) !== rank || row[3] !== 'V01' ||
        row[4] !== c || Number(row[5]) !== m || BigInt(row[6]) !== c4 || BigInt(row[7]) !== c6) throw Error('atlas mismatch: '+key)
    matched.add(key)
  }
  const expected = [...atlas.values()].filter(r=> Number(r[1])>=lo && Number(r[1])<=hi).length
  if (matched.size !== expected) throw Error('atlas row mismatch in '+pin.path)
  return {file:pin.path.split('/').pop(), git_blob_sha1:pin.sha, bytes:Number(pin.size), rows, classes, matched:matched.size}
}

function run(folder, indexPath) {
  const atlas = parseAtlas(readFileSync(indexPath))
  const [header,...pins] = readFileSync(join(__dirname, 'allcurves_50.csv'),'utf8').trim().split(/\r?\n/)
  assert.equal(header,'file,git_blob_sha1,sha256,bytes,models,classes,models_r0,models_r1,models_r2,models_r3,models_r4,classes_r0,classes_r1,classes_r2,classes_r3,classes_r4,atlas_matches')
  assert.equal(pins.length,50)
  const total = {shards:0, bytes:0, models:0, classes:0, by_rank_models:[0,0,0,0,0], by_rank_classes:[0,0,0,0,0], atlas_matches:0}
  for (const [idx,line] of pins.entries()) {
    const [file,sha,sha256,size,...expected] = line.split(',')
    const start = String(10000*idx).padStart(5,'0'), end = String(10000*idx+9999).padStart(5,'0')
    assert.equal(file,'allcurves.'+start+'-'+end)
    const bytes = readFileSync(join(folder,file))
    assert.equal(hash('sha256',bytes),sha256,file+' SHA-256')
    const object = Buffer.concat([Buffer.from('blob '+bytes.length+'\0'),bytes])
    assert.equal(hash('sha1',object),sha,file+' Git blob ID')
    const r=inspectShard(bytes.toString('latin1'),{path:file,sha,size},atlas)
    const models=r.rows.reduce((a,b)=>a+b,0), classes=r.classes.reduce((a,b)=>a+b,0)
    assert.deepEqual([models,classes,...r.rows,...r.classes,r.matched],expected.map(Number),file+' counts')
    total.shards++; total.bytes+=bytes.length; total.models+=models; total.classes+=classes; total.atlas_matches+=r.matched
    for (let k=0;k<5;k++) {total.by_rank_models[k]+=r.rows[k]; total.by_rank_classes[k]+=r.classes[k]}
  }
  assert.deepEqual(total,{shards:50,bytes:118184327,models:3064705,classes:2164260,by_rank_models:[1170876,1535669,348672,9487,1],by_rank_classes:[790258,1086046,279056,8899,1],atlas_matches:9488})
  console.log(JSON.stringify(total,null,2))
}
if (require.main === module) {
  if (process.argv.length!==4) throw Error('Usage: node replay_allcurves.cjs /path/to/allcurves /path/to/Atlas_V02_index.csv')
  run(process.argv[2],process.argv[3])
}
module.exports = {inspectShard, parseAtlas, run}

