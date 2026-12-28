import copy,itertools,unittest
from hspace_v04 import *
class Tests(unittest.TestCase):
 def test_01_replay(self):
    d=demo();self.assertEqual(check_space(d['space'],d['space_trust'],d['archive_trust']),example())
 def test_02_relation_semantics(self):
    d=demo();self.assertEqual([(f['t'],f['r']) for f in d['space']['frames']],[(1,0),(1,1),(1,2),(2,0),(3,0),(3,1),(3,2),(4,0),(4,1),(4,2)])
    self.assertEqual(d['space']['relations'],ROLES)
 def test_03_every_address(self):
    d=demo();s=d['space'];count=0
    for f in s['frames']:
      for i,v in enumerate(f['packet']['voxels']):
       z,rem=divmod(i,64);y,x=divmod(rem,8);self.assertEqual(voxel_at(s,f['t'],f['r'],x,y,z),v);count+=1
    self.assertGreater(count,0)
 def test_04_empty(self):
    a=Transceiver().archive();h=hash_obj(a);s=pack_hspace(a,h);self.assertEqual(check_space(s,hash_obj(s),h),a)
 def test_05_histories(self):
    for word in itertools.product('日月明',repeat=4):
     t=Transceiver()
     for g in word:t.submit(g,.3)
     a=t.archive();h=hash_obj(a);s=pack_hspace(a,h);self.assertEqual(check_space(s,hash_obj(s),h),a)
 def test_06_drop_rehashed(self):
    d=demo();s=d['space'];s['frames'].pop(1)
    with self.assertRaises(ValueError):check_space(s,hash_obj(s),d['archive_trust'])
 def test_07_move_rehashed(self):
    d=demo();s=d['space'];s['frames'][1]['r']=2
    with self.assertRaises(ValueError):check_space(s,hash_obj(s),d['archive_trust'])
 def test_08_reorder(self):
    d=demo();s=d['space'];s['frames'][:2]=reversed(s['frames'][:2])
    with self.assertRaises(ValueError):check_space(s,hash_obj(s),d['archive_trust'])
 def test_09_duplicate(self):
    d=demo();s=d['space'];s['frames'].insert(1,copy.deepcopy(s['frames'][0]))
    with self.assertRaises(ValueError):check_space(s,hash_obj(s),d['archive_trust'])
 def test_10_tamper(self):
    d=demo();s=d['space'];s['frames'][0]['packet']['voxels'][0]^=1
    with self.assertRaises(ValueError):check_space(s,hash_obj(s),d['archive_trust'])
 def test_11_wrong_root(self):
    d=demo()
    with self.assertRaises(ValueError):check_space(d['space'],'0'*64,d['archive_trust'])
 def test_12_forgery(self):
    d=demo();s=d['space'];f=s['frames'][-1];p=f['packet'];obj=json.loads(decode_raw(p,p['sha256']));obj['record']['future_echo']['value']=0.123;f['packet']=encode_raw(canon(obj))
    with self.assertRaises(ValueError):check_space(s,hash_obj(s),d['archive_trust'])
 def test_13_absent(self):
    d=demo()
    with self.assertRaises(KeyError):voxel_at(d['space'],2,1,0,0,0)
    with self.assertRaises(ValueError):voxel_at(d['space'],1,0,8,0,0)
 def test_14_roundtrip(self):
    for x in range(256):
     for y in (0,1,128,255):
      for z in (0,1,128,255):
       self.assertEqual(inverse(*forward(x,y,z)),(x,y,z))
if __name__=='__main__':unittest.main(verbosity=2)
